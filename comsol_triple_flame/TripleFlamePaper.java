/*
 * TripleFlamePaper.java
 * ---------------------------------------------------------------------------
 * COMSOL Multiphysics 5.4 - 6.3 (Java API). Reproduces the numerical results of
 *
 *   F. Al-Malki & J. Daou (2013), "Triple-flame propagation against a
 *   Poiseuille flow in a channel with porous walls", CTM 17(6), 983-1002.
 *
 * Model: eqs. (1)-(7), thermo-diffusive, one-step Arrhenius, Le_F = Le_O = 1,
 * alpha = 0.85. theta, yF, yO in a Coefficient Form PDE; the flame speed V
 * (variable Vf) is a global unknown pinned by theta(0, y*) = 0.5.
 *
 * One "case" is computed per batch run. The case is chosen by the line
 *      static String CASE = "...";
 * which run_paper.ps1 rewrites before compiling. Every case:
 *   1. builds the model for its (S, beta),
 *   2. runs a time-dependent start-up at A = 0, eps = 0.2,
 *   3. runs a chain of stationary continuation steps (auxiliary sweeps),
 *      each starting from the last solution of its parent step,
 *   4. writes, per step,  <CASE>__<step>.txt          (V, U, ... per value)
 *                    and  <CASE>__<step>__fields.txt  (omega, theta maps)
 *   5. writes <CASE>__DONE.txt when finished.
 *
 * Cases (paper figure in brackets):
 *   A_eps0.2              A = 0..10 and 0..-5 at eps = 0.2      (Figs 3*, 5, 7, 8)
 *   A_eps0.1              A = -5..5 at eps = 0.1               (Figs 3, 7)
 *   A_eps0.5 ... A_eps3.6 A = -5..5 at eps = 0.5,1,2,3,3.6     (Fig 7)
 *   eps_A-5 ... eps_A10   eps = 0.1..3.8 at A = -5,-1,0,1,5,10 (Figs 4, 6, 9, 10)
 *   beta15, beta20, beta25  A = 0..10, eps = 0.2               (Fig 8)
 *   S2                    S = 2, A = -10..10                   (Fig 11)
 *   S2_beta20, S2_beta30  S = 2, A = -5..5                     (Fig 12)
 *
 * Stability cases (extension, not in the paper): at selected points of a branch
 *   (a) an Eigenvalue study linearised about the steady solution, V held fixed:
 *       perturbations ~ exp(-lambda t), so growth rate sigma = -Re(lambda);
 *       one eigenvalue ~ 0 is the neutral translation mode of the flame;
 *   (b) a time-dependent run from the steady solution, kicked by a short hot
 *       spot ahead of the leading edge, recording V(t), theta_pin(t), max omega.
 *   stab_A        S = 1, eps = 0.2, A = -5..10, tests at A = -5, 0, 5, 10
 *   stab_eps      S = 1, A = 0, eps = 0.2..3.8, tests at eps = 0.2, 1, 2, 3, 3.5, 3.7
 *   stab_S2       S = 2, eps = 0.2, tests at A = -5, 0, 3, 5
 *   stab_Le2_eps  LeF = LeO = 2 (exploratory), A = 0, eps sweep, tests along it
 *   Outputs: <CASE>__stab_<step>_<value>__eig.txt, __modes.txt, __pert.txt
 * ---------------------------------------------------------------------------
 */

import com.comsol.model.*;
import com.comsol.model.util.*;
import java.util.*;

public class TripleFlamePaper {

  static String CASE = "A_eps0.2";      // <-- set by run_paper.ps1
  static final boolean SAVE_MPH = false; // true: also save <CASE>.mph (large files)

  // stability tests
  static final int    NEIGS     = 12;     // eigenvalues computed per test point
  static final String EIG_SHIFT = "0";    // search for eigenvalues closest to this value
  static final boolean PERT_TEST = true;  // also run the time-dependent perturbation test
  static final String T_PERT    = "range(0,0.25,30)";  // output times of that test

  // ---------------------------------------------------------------- case data
  static class Step {
    String tag, parent, par, list, fixedPar, fixedVal, fields, stab = "";
    Step(String tag, String parent, String par, String list,
         String fixedPar, String fixedVal, String fields) {
      this.tag = tag; this.parent = parent; this.par = par; this.list = list;
      this.fixedPar = fixedPar; this.fixedVal = fixedVal; this.fields = fields;
    }
  }
  static class Case {
    String s = "1", ze = "10", leF = "1", leO = "1";
    List<Step> steps = new ArrayList<Step>();
    Step add(String tag, String parent, String par, String list,
             String fixedPar, String fixedVal, String fields) {
      Step st = new Step(tag, parent, par, list, fixedPar, fixedVal, fields);
      steps.add(st);
      return st;
    }
  }

  /** Numbers a, a+h, ..., b (inclusive), printed without round-off noise. */
  static String lin(double a, double h, double b) {
    StringBuilder sb = new StringBuilder();
    int n = (int) Math.round((b - a) / h);
    for (int i = 0; i <= n; i++) {
      double v = Math.round((a + i * h) * 1e6) / 1e6;
      String t = (v == Math.rint(v)) ? String.valueOf((long) v) : String.valueOf(v);
      sb.append(i == 0 ? "" : " ").append(t);
    }
    return sb.toString();
  }

  /** eps from 0.2 up to 'to': steps of 0.2 up to 3, then 0.05 (towards extinction). */
  static String epsUp(double to) {
    double top = Math.min(to, 3.0);
    String s = lin(0.2, 0.2, 0.2 * Math.floor(top / 0.2 + 1e-9));
    double last = 0.2 * Math.floor(top / 0.2 + 1e-9);
    if (to > 3.0 + 1e-9) return s + " " + lin(3.05, 0.05, to);
    if (Math.abs(to - last) > 1e-9) s += " " + lin(to, 1, to);
    return s;
  }

  /** A from 0 to 'to' (either sign): steps of 0.5 up to |A| = 3, then 1. */
  static String aList(double to) {
    double sg = Math.signum(to), m = Math.abs(to);
    if (m <= 3 + 1e-9) return lin(0, 0.5 * sg, to);
    return lin(0, 0.5 * sg, 3 * sg) + " " + lin(4 * sg, sg, to);
  }

  static Case defineCase(String name) {
    Case c = new Case();
    String epsDown = "0.2 0.175 0.15 0.125 0.1";
    if (name.equals("A_eps0.2")) {
      c.add("Ap", "std1", "A", aList(10), "eps", "0.2", "0 3 5 10");
      c.add("Am", "std1", "A", aList(-5), "eps", "0.2", "-5");
    } else if (name.equals("A_eps0.1")) {
      c.add("E",  "std1", "eps", epsDown, "A", "0", "0.1");
      c.add("Ap", "E", "A", aList(5), "eps", "0.1", "");
      c.add("Am", "E", "A", aList(-5), "eps", "0.1", "");
    } else if (name.startsWith("A_eps")) {
      double e = Double.parseDouble(name.substring(5));
      c.add("E",  "std1", "eps", epsUp(e), "A", "0", "");
      String es = name.substring(5);
      c.add("Ap", "E", "A", lin(0, 1, 5), "eps", es, "");
      c.add("Am", "E", "A", lin(0, -1, -5), "eps", es, "");
    } else if (name.startsWith("eps_A")) {
      double a = Double.parseDouble(name.substring(5));
      String as = name.substring(5);
      String par = "std1";
      if (a != 0) {
        c.add("A", "std1", "A", aList(a), "eps", "0.2", "");
        par = "A";
      }
      c.add("Ed", par, "eps", epsDown, "A", as, "0.1");
      c.add("Eu", par, "eps", epsUp(3.8), "A", as, "1 2.4 3.5");
    } else if (name.startsWith("beta")) {
      c.ze = name.substring(4);
      c.add("Ap", "std1", "A", aList(10), "eps", "0.2", "10");
    } else if (name.equals("S2")) {
      c.s = "2";
      c.add("Ap", "std1", "A", aList(10), "eps", "0.2", "0 1 2 3 5 10");
      c.add("Am", "std1", "A", aList(-10), "eps", "0.2", "-1 -2 -3 -5 -10");
    } else if (name.startsWith("S2_beta")) {
      c.s = "2";
      c.ze = name.substring(7);
      c.add("Ap", "std1", "A", aList(5), "eps", "0.2", "5");
      c.add("Am", "std1", "A", aList(-5), "eps", "0.2", "-5");
    } else if (name.equals("stab_A")) {
      c.add("Ap", "std1", "A", aList(10), "eps", "0.2", "").stab = "0 5 10";
      c.add("Am", "std1", "A", aList(-5), "eps", "0.2", "").stab = "-5";
    } else if (name.equals("stab_eps")) {
      c.add("Eu", "std1", "eps", epsUp(3.8), "A", "0", "").stab = "0.2 1 2 3 3.5 3.7";
    } else if (name.equals("stab_S2")) {
      c.s = "2";
      c.add("Ap", "std1", "A", aList(5), "eps", "0.2", "").stab = "0 3 5";
      c.add("Am", "std1", "A", aList(-5), "eps", "0.2", "").stab = "-5";
    } else if (name.equals("stab_Le2_eps")) {
      c.leF = "2"; c.leO = "2";
      c.add("Eu", "std1", "eps", epsUp(3.8), "A", "0", "1").stab = "0.2 0.6 1 1.4 1.8 2.2 2.6 3";
    } else {
      throw new RuntimeException("Unknown case: " + name);
    }
    return c;
  }

  // ---------------------------------------------------------------- main
  public static void main(String[] args) {
    if (args != null && args.length > 0) CASE = args[0];
    run();
  }

  public static Model run() {
    Case c = defineCase(CASE);
    System.out.println("=== Case " + CASE + " : S = " + c.s + ", beta = " + c.ze
        + ", LeF = " + c.leF + ", LeO = " + c.leO + " ===");
    Model model = ModelUtil.create("Model");
    model.label(CASE + ".mph");
    build(model, c);

    // start-up
    model.study().create("std1");
    model.study("std1").label("Start-up (time-dependent), A = 0, eps = 0.2");
    model.study("std1").create("time", "Transient");
    model.study("std1").feature("time").set("tlist", "range(0,1,20)");
    trySet(model.study("std1").feature("time"), "rtolactive", "on");
    trySet(model.study("std1").feature("time"), "rtol", "1e-3");
    makeSolver(model, "std1", "sol1", false);
    datasetsAndEval(model, "std1", "sol1", "startup");
    boolean ok = solve(model, "sol1", "start-up");
    writeTable(model, "startup");
    if (!ok) { System.out.println("Start-up failed; stopping case."); return model; }

    // continuation chain
    Map<String, String> studyOf = new HashMap<String, String>();
    studyOf.put("std1", "std1");
    int k = 1;
    for (Step s : c.steps) {
      k++;
      String std = "std" + k, sol = "sol" + k;
      studyOf.put(s.tag, std);
      model.study().create(std);
      model.study(std).label(s.tag + ": " + s.par + " = " + s.list + " (" + s.fixedPar + " = " + s.fixedVal + ")");
      model.study(std).create("stat", "Stationary");
      StudyFeature f = model.study(std).feature("stat");
      trySet(f, "useinitsol", "on");
      trySet(f, "initmethod", "sol");
      trySet(f, "initstudy", studyOf.get(s.parent));
      trySet(f, "solnum", "last");
      f.set("useparam", "on");
      f.set("sweeptype", "filled");
      f.set("pname",    new String[]{s.fixedPar, s.par});
      f.set("plistarr", new String[]{s.fixedVal, s.list});
      f.set("punit",    new String[]{"", ""});
      trySet(f, "pcontinuationmode", "manual");
      trySet(f, "pcontinuation", s.par);
      makeSolver(model, std, sol, true);
      datasetsAndEval(model, std, sol, s.tag);
      solve(model, sol, s.tag);               // keeps converged values on failure
      writeTable(model, s.tag);
      if (s.fields != null && s.fields.length() > 0)
        fieldExport(model, s.tag, indicesOf(s.list, s.fields));
      if (s.stab != null && s.stab.trim().length() > 0)
        stabilityTests(model, s, std, sol);
    }

    if (SAVE_MPH) {
      try { model.save(CASE + ".mph"); } catch (Exception e) { System.out.println("Save failed: " + e.getMessage()); }
    }
    try {
      java.io.FileWriter w = new java.io.FileWriter(CASE + "__DONE.txt");
      w.write("done\n"); w.close();
    } catch (Exception e) { System.out.println("Could not write DONE marker: " + e.getMessage()); }
    System.out.println("=== Case " + CASE + " finished ===");
    return model;
  }

  // ---------------------------------------------------------------- stability
  /** Eigenvalue study and perturbation test at each value of s.stab. */
  static void stabilityTests(Model model, Step s, String std, String sol) {
    for (String v : s.stab.trim().split("\\s+")) {
      String idx = indicesOf(s.list, v);
      if (idx.length() == 0) { System.out.println("Stability value " + v + " not in list"); continue; }
      if (!converged(model, s.tag, s.par, v)) {
        System.out.println("Skipping stability at " + s.par + " = " + v + " (not reached)");
        continue;
      }
      String id = s.tag + "_" + v.replace("-", "m").replace(".", "p");
      String base = CASE + "__stab_" + s.tag + "_" + v;

      // (a) linear stability: eigenvalues about the steady solution, V fixed
      String se = "stdE_" + id, so = "solE_" + id;
      model.study().create(se);
      model.study(se).label("Eigenvalues at " + s.par + " = " + v + " (" + s.fixedPar + " = " + s.fixedVal + ")");
      model.study(se).create("eig", "Eigenvalue");
      StudyFeature f = model.study(se).feature("eig");
      trySet(f, "neigsactive", "on");
      trySet(f, "neigs", String.valueOf(NEIGS));
      trySet(f, "shiftactive", "on");
      trySet(f, "shift", EIG_SHIFT);
      trySet(f, "linpmethod", "sol");             // linearisation point = steady solution
      trySet(f, "linpstudy", std);
      trySet(f, "linpsol", sol);
      trySet(f, "linpsolnum", idx);
      trySet(f, "useinitsol", "on");
      trySet(f, "initmethod", "sol");
      trySet(f, "initstudy", std);
      trySet(f, "solnum", idx);
      f.set("useparam", "on");
      f.set("sweeptype", "filled");
      f.set("pname",    new String[]{"eigm", s.fixedPar, s.par});
      f.set("plistarr", new String[]{"1", s.fixedVal, v});
      f.set("punit",    new String[]{"", "", ""});
      makeSolver(model, se, so, false);
      try {   // linearisation point also on the solver's dependent-variables node
        model.sol(so).feature("v1").set("initmethod", "sol");
        model.sol(so).feature("v1").set("initsol", sol);
        model.sol(so).feature("v1").set("solnum", idx);
        model.sol(so).feature("v1").set("notsolmethod", "sol");
        model.sol(so).feature("v1").set("notsol", sol);
        model.sol(so).feature("v1").set("notsolnum", idx);
      } catch (Exception e) { System.out.println("v1 linearisation settings: " + e.getMessage()); }
      if (solve(model, so, "eigenvalues at " + s.par + " = " + v)) {
        String ds = "ds_E_" + id, tb = "tbl_E_" + id, ge = "gev_E_" + id;
        model.result().dataset().create(ds, "Solution");
        model.result().dataset(ds).set("solution", so);
        model.result().table().create(tb, "Table");
        model.result().numerical().create(ge, "EvalGlobal");
        model.result().numerical(ge).set("data", ds);
        model.result().numerical(ge).set("expr", new String[]{
            "real(lambda)", "imag(lambda)", "-real(lambda)",
            "pin(abs(theta))/maxop1(abs(theta))", "intop1(abs(d(theta,x))^2)/intop1(abs(theta)^2)"});
        model.result().numerical(ge).set("descr", new String[]{
            "Re lambda", "Im lambda", "growth rate sigma = -Re lambda",
            "mode amplitude at pin / max", "mean x-wavenumber^2 of mode"});
        model.result().numerical(ge).set("table", tb);
        exportTable(model, ge, tb, base + "__eig.txt");
        modeExport(model, ds, id, base + "__modes.txt");
      }

      // (b) nonlinear check: hot-spot kick, then free evolution (V controller active)
      if (!PERT_TEST) continue;
      String sp = "stdP_" + id, sop = "solP_" + id;
      model.study().create(sp);
      model.study(sp).label("Perturbation test at " + s.par + " = " + v);
      model.study(sp).create("time", "Transient");
      StudyFeature t = model.study(sp).feature("time");
      t.set("tlist", T_PERT);
      trySet(t, "rtolactive", "on");
      trySet(t, "rtol", "1e-4");
      trySet(t, "useinitsol", "on");
      trySet(t, "initmethod", "sol");
      trySet(t, "initstudy", std);
      trySet(t, "solnum", idx);
      t.set("useparam", "on");
      t.set("sweeptype", "filled");
      t.set("pname",    new String[]{s.fixedPar, s.par});
      t.set("plistarr", new String[]{s.fixedVal, v});
      t.set("punit",    new String[]{"", ""});
      makeSolver(model, sp, sop, false);
      try { model.sol(sop).feature("t1").set("maxstep", "0.1"); }  // resolve the pulse
      catch (Exception e) { System.out.println("maxstep not set: " + e.getMessage()); }
      solve(model, sop, "perturbation test at " + s.par + " = " + v);
      String ds = "ds_P_" + id, tb = "tbl_P_" + id, ge = "gev_P_" + id;
      model.result().dataset().create(ds, "Solution");
      model.result().dataset(ds).set("solution", sop);
      model.result().table().create(tb, "Table");
      model.result().numerical().create(ge, "EvalGlobal");
      model.result().numerical(ge).set("data", ds);
      model.result().numerical(ge).set("expr", new String[]{"t", "Vf", "pin(theta)", "maxop1(om)"});
      model.result().numerical(ge).set("descr", new String[]{"time", "V", "theta at pin", "max omega"});
      model.result().numerical(ge).set("table", tb);
      exportTable(model, ge, tb, base + "__pert.txt");
    }
  }

  /** True if the step's sweep produced a solution at par = v (from its table). */
  static boolean converged(Model model, String tag, String par, String v) {
    try {
      double[][] r = model.result().table("tbl_" + tag).getReal();
      int col = par.equals("A") ? r[0].length - 9 : r[0].length - 8;   // A, eps columns
      for (double[] row : r) if (Math.abs(row[col] - Double.parseDouble(v)) < 1e-9) return true;
      return false;
    } catch (Exception e) {
      return true;   // cannot tell: try anyway
    }
  }

  static void exportTable(Model model, String gev, String tbl, String file) {
    try {
      model.result().numerical(gev).setResult();
      String ex = "x_" + tbl;
      model.result().export().create(ex, "Table");
      model.result().export(ex).set("table", tbl);
      model.result().export(ex).set("filename", file);
      model.result().export(ex).run();
      System.out.println("Wrote " + file);
    } catch (Exception e) {
      System.out.println("Table " + file + " not written: " + e.getMessage());
    }
  }

  /** Real part of theta for every eigenmode, normalised, on a coarse grid. */
  static void modeExport(Model model, String ds, String id, String file) {
    String ex = "m_" + id;
    try {
      model.result().export().create(ex, "Data");
      model.result().export(ex).set("data", ds);
      model.result().export(ex).set("expr", new String[]{"real(theta)/maxop1(abs(theta))"});
      model.result().export(ex).set("descr", new String[]{"mode"});
      model.result().export(ex).set("location", "grid");
      model.result().export(ex).set("gridx2", "range(-5,0.08,10)");
      model.result().export(ex).set("gridy2", "range(-4,0.08,4)");
      model.result().export(ex).set("filename", file);
      model.result().export(ex).run();
      System.out.println("Wrote " + file);
    } catch (Exception e) {
      System.out.println("Mode export " + file + " failed: " + e.getMessage());
    }
  }

  // ---------------------------------------------------------------- solving
  static void makeSolver(Model model, String std, String sol, boolean stationary) {
    model.sol().create(sol);
    model.sol(sol).study(std);
    model.sol(sol).attach(std);
    model.sol(sol).createAutoSequence(std);
    if (stationary) {
      try {
        model.sol(sol).feature("s1").feature("fc1").set("maxiter", "60");
        model.sol(sol).feature("s1").feature("fc1").set("dtech", "auto");
        model.sol(sol).feature("s1").feature("fc1").set("ntermauto", "tol");
      } catch (Exception e) { System.out.println("Solver tuning skipped: " + e.getMessage()); }
    }
  }

  static boolean solve(Model model, String sol, String what) {
    System.out.println("--- Solving " + what + " ---");
    try { model.sol(sol).runAll(); return true; }
    catch (Exception e) {
      System.out.println("*** " + what + " stopped early: " + e.getMessage());
      return false;
    }
  }

  // ---------------------------------------------------------------- output
  static final String[] EXPR = {"A", "eps", "Ze", "Sst", "Vf",
      "Vf+A*(1-((1-Sst)/(1+Sst)+ystar/Ze)^2)", "V_asym", "maxop1(om)", "pin(theta)"};
  static final String[] DESCR = {"A", "eps", "beta", "S", "V", "U = V + u(y*)",
      "V asymptotic eq.(17)", "max omega", "theta at pin"};

  static void datasetsAndEval(Model model, String std, String sol, String tag) {
    String ds = "ds_" + tag, gev = "gev_" + tag, tbl = "tbl_" + tag;
    model.result().dataset().create(ds, "Solution");
    model.result().dataset(ds).set("solution", sol);
    model.result().table().create(tbl, "Table");
    model.result().numerical().create(gev, "EvalGlobal");
    model.result().numerical(gev).set("data", ds);
    model.result().numerical(gev).set("expr", EXPR);
    model.result().numerical(gev).set("descr", DESCR);
    model.result().numerical(gev).set("table", tbl);
  }

  static void writeTable(Model model, String tag) {
    String file = CASE + "__" + tag + ".txt";
    try {
      model.result().numerical("gev_" + tag).setResult();
      String exp = "exp_" + tag;
      model.result().export().create(exp, "Table");
      model.result().export(exp).set("table", "tbl_" + tag);
      model.result().export(exp).set("filename", file);
      model.result().export(exp).run();
      System.out.println("Wrote " + file);
    } catch (Exception e) {
      System.out.println("Table " + file + " not written: " + e.getMessage());
    }
  }

  /** 1-based positions of the 'wanted' values in a space-separated list. */
  static String indicesOf(String list, String wanted) {
    String[] L = list.trim().split("\\s+"), W = wanted.trim().split("\\s+");
    StringBuilder sb = new StringBuilder();
    for (String w : W)
      for (int i = 0; i < L.length; i++)
        if (Math.abs(Double.parseDouble(L[i]) - Double.parseDouble(w)) < 1e-9) {
          sb.append(sb.length() == 0 ? "" : ",").append(i + 1);
          break;
        }
    return sb.toString();
  }

  /** omega/max(omega) and theta on x in [-5,10], y in [-4,4], step 0.04. */
  static void fieldExport(Model model, String tag, String indices) {
    String ex = "fld_" + tag, file = CASE + "__" + tag + "__fields.txt";
    try {
      model.result().export().create(ex, "Data");
      model.result().export(ex).set("data", "ds_" + tag);
      model.result().export(ex).set("expr", new String[]{"omN", "theta"});
      model.result().export(ex).set("descr", new String[]{"omega/max(omega)", "theta"});
      model.result().export(ex).set("location", "grid");
      model.result().export(ex).set("gridx2", "range(-5,0.04,10)");
      model.result().export(ex).set("gridy2", "range(-4,0.04,4)");
      model.result().export(ex).set("filename", file);
      boolean done = false;
      try {
        model.result().export(ex).set("looplevelinput", new String[]{"manualindices"});
        model.result().export(ex).set("looplevelindices", new String[]{indices});
        model.result().export(ex).run();
        done = true;
      } catch (Exception e) {
        System.out.println("Selected-value export failed, exporting all values: " + e.getMessage());
        try { model.result().export(ex).set("looplevelinput", new String[]{"all"}); }
        catch (Exception e2) { /* keep default */ }
      }
      if (!done) model.result().export(ex).run();
      System.out.println("Wrote " + file);
    } catch (Exception e) {
      System.out.println("Field export " + file + " failed: " + e.getMessage());
    }
  }

  // =========================================================================
  //  MODEL DEFINITION (geometry, physics, mesh) - same as TripleFlamePoiseuille
  // =========================================================================
  public static void build(Model model, Case c) {

    // ---------------------------------------------------------------- params
    // physical / chemical parameters (paper default values, Section 4.1)
    model.param().set("Ze",     c.ze,    "Zeldovich number beta");
    model.param().set("alph",   "0.85",  "Heat release parameter alpha=(Tad-Tu)/Tad");
    model.param().set("Sst",    c.s,     "Normalised stoichiometric coefficient S");
    model.param().set("LeF",    c.leF,   "Fuel Lewis number");
    model.param().set("LeO",    c.leO,   "Oxidiser Lewis number");
    model.param().set("eps",    "0.2",   "Flame thickness / (L/beta)");
    model.param().set("A",      "0",     "Flow amplitude A = A~/SL0");

    // channel walls in the scaled coordinate y = beta (Y - Yst)/L
    model.param().set("yFw",    "2*Ze*Sst/(1+Sst)", "Fuel-side wall  y-location");
    model.param().set("yOw",    "2*Ze/(1+Sst)",     "Oxidiser-side wall |y|-location");

    // computational box and refinement zones
    model.param().set("xL",     "30",    "Upstream length (x = -xL)");
    model.param().set("xR",     "60",    "Downstream length (x = +xR)");
    model.param().set("x1L",    "6",     "Refined zone: upstream extent");
    model.param().set("x1R",    "25",    "Refined zone: downstream extent");
    model.param().set("y1F",    "min(0.8*yFw,8)", "Refined zone: fuel-side extent");
    model.param().set("y1O",    "min(0.8*yOw,8)", "Refined zone: oxidiser-side extent");
    model.param().set("x2L",    "1.5",   "Fine zone (leading edge): upstream extent");
    model.param().set("x2R",    "3",     "Fine zone (leading edge): downstream extent");
    model.param().set("y2",     "2",     "Fine zone half-height about y_pin");
    model.param().set("hfine",  "0.02",  "Max element size, leading-edge zone");
    model.param().set("hmed",   "0.15",  "Max element size, triple-flame zone");
    model.param().set("hcoarse","0.8",   "Max element size, elsewhere");

    // asymptotic results of Section 3 (used for initial V and comparison)
    model.param().set("lF",     "Ze*(LeF-1)", "Reduced fuel Lewis number");
    model.param().set("lO",     "Ze*(LeO-1)", "Reduced oxidiser Lewis number");
    model.param().set("ystar",  "(Sst-1)/(Sst+1)*(1+abs(Sst-1)/(Sst+1))", "Leading edge y*, eq.(12)");
    model.param().set("SLs",    "sqrt(2)*sqrt(Sst+1)/(Sst+1-abs(Sst-1))*exp(-0.5*abs(Sst-1)/(Sst+1))",
                    "S_Lo(y*), eq.(14)");
    model.param().set("f2s",    "(Sst+1)/((Sst+1+abs(Sst-1))*sqrt(2))", "f0''(y*), eq.(15)");
    model.param().set("V_asym", "SLs-4*Sst/(1+Sst)^2*A-(1+lF/(Sst+1)+Sst*lO/(Sst+1))*eps*f2s",
                    "Asymptotic flame speed, eq.(17)");
    model.param().set("V0",     "V_asym", "Initial guess for V");

    // pinning condition and speed controller
    model.param().set("ypin",      "ystar", "Pinning point y-location (x = 0)");
    model.param().set("theta_pin", "0.5",   "Temperature imposed at pinning point");
    model.param().set("tauV",      "1",     "Controller integral time (time study only)");
    model.param().set("tauD",      "1",     "Controller damping time (time study only)");

    // stability tests
    model.param().set("eigm",   "0",    "1 in eigenvalue studies: V held fixed (dV = 0)");
    model.param().set("pertAmp","0.25", "Hot-spot pulse amplitude (perturbation test)");
    model.param().set("pertX",  "-1",   "Hot-spot x (ahead of the leading edge)");
    model.param().set("pertY",  "ypin", "Hot-spot y");
    model.param().set("pertR",  "0.5",  "Hot-spot radius");
    model.param().set("pertT1", "0.5",  "Pulse start time");
    model.param().set("pertT2", "1.5",  "Pulse end time");

    // initial guess shape
    model.param().set("cIC",    "0.15",          "Curvature of initial front x = cIC*(y-ypin)^2");
    model.param().set("dIC",    "max(eps,0.15)", "Thickness of initial front");

    // ---------------------------------------------------------------- component
    model.component().create("comp1", true);
    ModelNode comp = model.component("comp1");

    // ---------------------------------------------------------------- geometry
    comp.geom().create("geom1", 2);
    GeomSequence g = comp.geom("geom1");

    g.create("r1", "Rectangle");                       // channel
    g.feature("r1").set("pos",  new String[]{"-xL", "-yOw"});
    g.feature("r1").set("size", new String[]{"xL+xR", "yFw+yOw"});

    g.create("r2", "Rectangle");                       // triple-flame zone
    g.feature("r2").set("pos",  new String[]{"-x1L", "-y1O"});
    g.feature("r2").set("size", new String[]{"x1L+x1R", "y1F+y1O"});

    g.create("r3", "Rectangle");                       // leading-edge zone
    g.feature("r3").set("pos",  new String[]{"-x2L", "ypin-y2"});
    g.feature("r3").set("size", new String[]{"x2L+x2R", "2*y2"});

    g.create("pt1", "Point");                          // pinning point
    g.feature("pt1").set("p", new String[][]{{"0"}, {"ypin"}});

    g.run();

    // ---------------------------------------------------------------- selections
    String tol = "1e-4";
    box(comp, "selIn",  1, "-xL-" + tol, "-xL+" + tol, "-yOw-1", "yFw+1");
    box(comp, "selOut", 1, "xR-" + tol,  "xR+" + tol,  "-yOw-1", "yFw+1");
    box(comp, "selTop", 1, "-xL-1", "xR+1", "yFw-" + tol,  "yFw+" + tol);
    box(comp, "selBot", 1, "-xL-1", "xR+1", "-yOw-" + tol, "-yOw+" + tol);
    box(comp, "selMid", 2, "-x1L-" + tol, "x1R+" + tol, "-y1O-" + tol, "y1F+" + tol);
    box(comp, "selFine",2, "-x2L-" + tol, "x2R+" + tol, "ypin-y2-" + tol, "ypin+y2+" + tol);
    box(comp, "selPin", 0, "-" + tol, tol, "ypin-" + tol, "ypin+" + tol);

    comp.selection().create("selDir", "Union");
    comp.selection("selDir").set("entitydim", 1);
    comp.selection("selDir").set("input", new String[]{"selIn", "selTop", "selBot"});
    comp.selection("selDir").label("Dirichlet boundaries (inlet + porous walls)");

    // ---------------------------------------------------------------- operators
    comp.cpl().create("pin", "Integration");           // point evaluation
    comp.cpl("pin").selection().geom("geom1", 0);
    comp.cpl("pin").selection().named("selPin");
    comp.cpl("pin").label("Pinning-point evaluation");

    comp.cpl().create("maxop1", "Maximum");
    comp.cpl("maxop1").selection().geom("geom1", 2);
    comp.cpl("maxop1").selection().all();

    comp.cpl().create("intop1", "Integration");
    comp.cpl("intop1").selection().geom("geom1", 2);
    comp.cpl("intop1").selection().all();

    // ---------------------------------------------------------------- variables
    comp.variable().create("var1");
    comp.variable("var1").set("uP",   "A*(1-((1-Sst)/(1+Sst)+y/Ze)^2)",   "Poiseuille flow u(y), eq.(5)");
    comp.variable("var1").set("yF0",  "1+(1+Sst)*y/(2*Ze)",               "Frozen fuel profile, eq.(6b)");
    comp.variable("var1").set("yO0",  "1-(1+Sst)*y/(2*Ze*Sst)",           "Frozen oxidiser profile, eq.(6c)");
    comp.variable("var1").set("om",   "Ze^3/(4*LeF*LeO)*max(yF,0)*max(yO,0)*exp(Ze*(theta-1)/(1+alph*(theta-1)))",
                  "Reaction rate omega");
    comp.variable("var1").set("omN",  "om/maxop1(om)",                    "Normalised reaction rate");
    comp.variable("var1").set("thBS", "max(min(yF0,yO0),0)",              "Burke-Schumann temperature (Le=1)");
    comp.variable("var1").set("Hic",  "0.5*(1+tanh((x-cIC*(y-ypin)^2)/dIC))", "Initial front indicator");
    comp.variable("var1").set("thI",  "Hic*thBS",                         "Initial theta");
    comp.variable("var1").set("yFI",  "max(yF0-thI,0)",                   "Initial yF");
    comp.variable("var1").set("yOI",  "max(yO0-thI,0)",                   "Initial yO");
    comp.variable("var1").set("SLloc","Vf+uP",                            "Local burning speed V+u(y)");

    // ---------------------------------------------------------------- PDEs
    comp.physics().create("c", "CoefficientFormPDE", "geom1",
                          new String[][]{{"theta", "yF", "yO"}});
    try {
      comp.physics("c").field("dimensionless").component(new String[]{"theta", "yF", "yO"});
    } catch (Exception e) { /* names already set by create() */ }
    comp.physics("c").label("Thermo-diffusive equations (1)-(3)");

    String[] D  = {"eps", "eps/LeF", "eps/LeO"};
    // 'pert' is zero at t = 0, hence in all stationary and eigenvalue studies
    comp.variable("var1").set("pert",
        "pertAmp*(t>pertT1)*(t<pertT2)*sin(pi*(t-pertT1)/(pertT2-pertT1))^2"
        + "*exp(-((x-pertX)^2+(y-pertY)^2)/pertR^2)", "Hot-spot pulse (perturbation test)");
    String[] fS = {"om/eps+pert", "-om/eps", "-om/eps"};
    comp.physics("c").feature("cfeq1").set("c",  tensorDiag(D));                          // diffusion
    comp.physics("c").feature("cfeq1").set("a",  scalarMat(new String[]{"0", "0", "0"}));
    comp.physics("c").feature("cfeq1").set("f",  vec(fS));                                // +-omega/eps
    comp.physics("c").feature("cfeq1").set("ea", scalarMat(new String[]{"0", "0", "0"}));
    comp.physics("c").feature("cfeq1").set("da", scalarMat(new String[]{"1", "1", "1"}));  // d/dt (time study)
    comp.physics("c").feature("cfeq1").set("al", vec2Mat(new String[]{"0", "0", "0"}, "0"));
    comp.physics("c").feature("cfeq1").set("be", vec2Mat(new String[]{"Vf+uP", "Vf+uP", "Vf+uP"}, "0")); // (V+u) d/dx
    comp.physics("c").feature("cfeq1").set("ga", new String[][]{{"0", "0"}, {"0", "0"}, {"0", "0"}});

    comp.physics("c").feature("init1").set("theta", "thI");
    comp.physics("c").feature("init1").set("yF",    "yFI");
    comp.physics("c").feature("init1").set("yO",    "yOI");

    comp.physics("c").create("dir1", "DirichletBoundary", 1);
    comp.physics("c").feature("dir1").selection().named("selDir");
    comp.physics("c").feature("dir1").set("r", new String[][]{{"0"}, {"yF0"}, {"yO0"}});
    comp.physics("c").feature("dir1").label("Frozen profiles, eq.(6)");
    // Outlet x = xR : default "Zero Flux" = homogeneous Neumann, eq.(7).

    // ---------------------------------------------------------------- V (global)
    comp.physics().create("ge", "GlobalEquations", "geom1");
    comp.physics("ge").label("Flame speed eigenvalue V");
    comp.physics("ge").feature("ge1").setIndex("name",          "Vf", 0, 0);
    comp.physics("ge").feature("ge1").setIndex("equation",      "(1-eigm)*(tauV*Vft-(pin(theta)-theta_pin)-tauD*pin(thetat))+eigm*Vf", 0, 0);
    comp.physics("ge").feature("ge1").setIndex("initialValueU", "V0", 0, 0);
    comp.physics("ge").feature("ge1").setIndex("initialValueUt","0",  0, 0);
    comp.physics("ge").feature("ge1").setIndex("description",   "Flame speed V", 0, 0);

    // ---------------------------------------------------------------- mesh
    comp.mesh().create("mesh1");
    MeshSequence m = comp.mesh("mesh1");
    m.feature("size").set("custom", "on");
    m.feature("size").set("hmax",   "hcoarse");
    m.feature("size").set("hmin",   "hfine/4");
    m.feature("size").set("hgrad",  "1.15");
    m.create("ftri1", "FreeTri");
    m.feature("ftri1").create("size1", "Size");
    m.feature("ftri1").feature("size1").selection().geom("geom1", 2);
    m.feature("ftri1").feature("size1").selection().named("selMid");
    m.feature("ftri1").feature("size1").set("custom", "on");
    m.feature("ftri1").feature("size1").set("hmaxactive", true);
    m.feature("ftri1").feature("size1").set("hmax", "hmed");
    m.feature("ftri1").create("size2", "Size");          // later node wins
    m.feature("ftri1").feature("size2").selection().geom("geom1", 2);
    m.feature("ftri1").feature("size2").selection().named("selFine");
    m.feature("ftri1").feature("size2").set("custom", "on");
    m.feature("ftri1").feature("size2").set("hmaxactive", true);
    m.feature("ftri1").feature("size2").set("hmax", "hfine");
    m.run();
  }

  // =========================================================================
  //  HELPERS
  // =========================================================================
  static void box(ModelNode comp, String tag, int dim,
                  String xmin, String xmax, String ymin, String ymax) {
    comp.selection().create(tag, "Box");
    comp.selection(tag).set("entitydim", dim);
    comp.selection(tag).set("xmin", xmin);
    comp.selection(tag).set("xmax", xmax);
    comp.selection(tag).set("ymin", ymin);
    comp.selection(tag).set("ymax", ymax);
    comp.selection(tag).set("condition", "inside");
  }

  /** N x N matrix of isotropic 2x2 diffusion tensors, diagonal in species. */
  static String[][] tensorDiag(String[] d) {
    int n = d.length;
    String[][] c = new String[n * n][];
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++)
        c[j * n + i] = (i == j) ? new String[]{d[i], "0", "0", d[i]}
                                : new String[]{"0", "0", "0", "0"};
    return c;
  }

  /** N x N matrix of scalars, diagonal entries given. */
  static String[][] scalarMat(String[] diag) {
    int n = diag.length;
    String[][] a = new String[n * n][];
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++)
        a[j * n + i] = new String[]{(i == j) ? diag[i] : "0"};
    return a;
  }

  /** N x N matrix of 2-vectors (x-component on the diagonal, y-component given). */
  static String[][] vec2Mat(String[] diagX, String diagY) {
    int n = diagX.length;
    String[][] b = new String[n * n][];
    for (int j = 0; j < n; j++)
      for (int i = 0; i < n; i++)
        b[j * n + i] = (i == j) ? new String[]{diagX[i], diagY}
                                : new String[]{"0", "0"};
    return b;
  }

  /** N-vector of scalars. */
  static String[][] vec(String[] f) {
    String[][] r = new String[f.length][];
    for (int i = 0; i < f.length; i++) r[i] = new String[]{f[i]};
    return r;
  }

  static void trySet(StudyFeature f, String prop, String val) {
    try { f.set(prop, val); }
    catch (Exception e) { System.out.println("Property " + prop + " not set: " + e.getMessage()); }
  }

}
