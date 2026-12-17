/*
 * TripleFlamePoiseuille.java
 * ---------------------------------------------------------------------------
 * COMSOL Multiphysics (5.4 ... 6.3) Java-API model for
 *
 *   F. Al-Malki & J. Daou (2013), "Triple-flame propagation against a
 *   Poiseuille flow in a channel with porous walls",
 *   Combust. Theory Model. 17(6), 983-1002.
 *
 * Thermo-diffusive, constant-density model, one-step Arrhenius chemistry,
 * written in the frame attached to the flame (eqs. (1)-(7) of the paper):
 *
 *   (V+u(y)) d(theta)/dx = eps      * Lap(theta) + omega/eps
 *   (V+u(y)) d(yF)/dx    = eps/LeF  * Lap(yF)    - omega/eps
 *   (V+u(y)) d(yO)/dx    = eps/LeO  * Lap(yO)    - omega/eps
 *
 *   u(y)  = A*(1 - ((1-S)/(1+S) + y/beta)^2)                         (5)
 *   omega = beta^3/(4 LeF LeO) yF yO exp(beta(theta-1)/(1+alpha(theta-1)))
 *
 *   x -> -inf, y = 2 beta S/(1+S), y = -2 beta/(1+S)   (porous walls):
 *       theta = 0, yF = 1+(1+S)y/(2beta), yO = 1-(1+S)y/(2 beta S)   (6)
 *   x -> +inf : d/dx = 0                                              (7)
 *
 * The eigenvalue V (flame speed, V>0 = propagation to the left) is an extra
 * GLOBAL unknown, fixed by a pinning condition  theta(0, y_pin) = theta_pin.
 *
 * Implementation
 *   - Coefficient Form PDE "c" with 3 dependent variables (theta, yF, yO),
 *     quadratic Lagrange elements, built-in streamline/crosswind stabilisation.
 *   - Global Equation "ge" for V (named Vf). ONE equation serves both studies:
 *         tauV*dVf/dt - (theta_p - theta_pin) - tauD*d(theta_p)/dt = 0
 *     * Time-dependent study: a damped PI-type controller that drives the
 *       flame onto the pinning point (pseudo-transient start-up).
 *     * Stationary study: time derivatives vanish -> exact pinning
 *       constraint theta(0,y_pin) = theta_pin, V solved for by Newton.
 *   - Study 1: time-dependent relaxation from a Burke-Schumann initial guess.
 *   - Study 2: stationary, continuation (auxiliary sweep) in A.
 *   - Study 3: stationary, continuation in eps (up to extinction ~3.7).
 *
 * How to run (see README.md for details)
 *   comsolcompile TripleFlamePoiseuille.java
 *   comsolbatch  -inputfile TripleFlamePoiseuille.class
 *   (or: comsol batch -inputfile ...  on Windows/Linux, depending on install)
 *
 * Author note: dimensionless model - COMSOL may show unit warnings (orange
 * expressions) because x,y carry metres. They are harmless; to silence them
 * set Root node > Unit system = None in the GUI.
 * ---------------------------------------------------------------------------
 */

import com.comsol.model.*;
import com.comsol.model.util.*;

public class TripleFlamePoiseuille {

  // ---- user switches -------------------------------------------------------
  static final boolean RUN_STUDY1 = true;   // time-dependent start-up (needed once)
  static final boolean RUN_STUDY2 = true;   // stationary continuation in A
  static final boolean RUN_STUDY3 = false;  // stationary continuation in eps
  static final String  MPH_NAME   = "triple_flame_poiseuille.mph";

  public static void main(String[] args) {
    run();
  }

  public static Model run() {
    Model model = ModelUtil.create("Model");
    model.label(MPH_NAME);
    build(model);
    solve(model);
    results(model);
    try {
      model.save(MPH_NAME);
    } catch (Exception e) {
      System.out.println("Could not save model: " + e.getMessage());
    }
    return model;
  }

  // =========================================================================
  //  MODEL DEFINITION
  // =========================================================================
  public static void build(Model model) {

    // ---------------------------------------------------------------- params
    // physical / chemical parameters (paper default values, Section 4.1)
    model.param().set("Ze",     "10",    "Zeldovich number beta");
    model.param().set("alph",   "0.85",  "Heat release parameter alpha=(Tad-Tu)/Tad");
    model.param().set("Sst",    "1",     "Normalised stoichiometric coefficient S");
    model.param().set("LeF",    "1",     "Fuel Lewis number");
    model.param().set("LeO",    "1",     "Oxidiser Lewis number");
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
    g.feature("r2").set("pos",  new String[]{"-x1L", "-0.8*yOw"});
    g.feature("r2").set("size", new String[]{"x1L+x1R", "0.8*(yFw+yOw)"});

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
    box(comp, "selMid", 2, "-x1L-" + tol, "x1R+" + tol, "-0.8*yOw-" + tol, "0.8*yFw+" + tol);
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
    String[] fS = {"om/eps", "-om/eps", "-om/eps"};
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
    comp.physics("ge").feature("ge1").setIndex("equation",      "tauV*Vft-(pin(theta)-theta_pin)-tauD*pin(thetat)", 0, 0);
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

    // ---------------------------------------------------------------- studies
    // Study 1: pseudo-transient start-up (A, eps = current parameter values)
    model.study().create("std1");
    model.study("std1").label("1 - Time-dependent start-up");
    model.study("std1").create("time", "Transient");
    model.study("std1").feature("time").set("tlist", "range(0,1,20)");
    trySet(model.study("std1").feature("time"), "rtolactive", "on");
    trySet(model.study("std1").feature("time"), "rtol", "1e-3");

    // Study 2: stationary continuation in A, starting from Study 1
    model.study().create("std2");
    model.study("std2").label("2 - Stationary, continuation in A");
    model.study("std2").create("stat", "Stationary");
    initFromStudy(model.study("std2").feature("stat"), "std1");
    auxSweep(model.study("std2").feature("stat"), "A",
             "0 0.5 1 1.5 2 3 4 5 6 7 8 9 10");

    // Study 3: stationary continuation in eps, starting from Study 1
    model.study().create("std3");
    model.study("std3").label("3 - Stationary, continuation in eps");
    model.study("std3").create("stat", "Stationary");
    initFromStudy(model.study("std3").feature("stat"), "std1");
    auxSweep(model.study("std3").feature("stat"), "eps",
             "range(0.2,0.1,3.0) range(3.05,0.05,3.8)");

    // ---------------------------------------------------------------- solvers
    for (int k = 1; k <= 3; k++) {
      String sol = "sol" + k, std = "std" + k;
      model.sol().create(sol);
      model.sol(sol).study(std);
      model.sol(sol).attach(std);
      model.sol(sol).createAutoSequence(std);
    }
    // Robust Newton for the stationary continuations
    for (int k = 2; k <= 3; k++) {
      try {
        SolverFeature fc = model.sol("sol" + k).feature("s1").feature("fc1");
        fc.set("maxiter", "60");
        fc.set("dtech", "auto");             // automatic damped Newton
        fc.set("ntermauto", "tol");
      } catch (Exception e) {
        System.out.println("Solver tuning skipped (sol" + k + "): " + e.getMessage());
      }
    }

    // datasets
    model.result().dataset().create("dTime", "Solution");
    model.result().dataset("dTime").set("solution", "sol1");
    model.result().dataset().create("dA", "Solution");
    model.result().dataset("dA").set("solution", "sol2");
    model.result().dataset().create("dEps", "Solution");
    model.result().dataset("dEps").set("solution", "sol3");
  }

  // =========================================================================
  //  SOLVE
  // =========================================================================
  public static void solve(Model model) {
    if (RUN_STUDY1) {
      System.out.println("Running Study 1 (time-dependent start-up) ...");
      model.sol("sol1").runAll();
    }
    if (RUN_STUDY2) {
      System.out.println("Running Study 2 (continuation in A) ...");
      try { model.sol("sol2").runAll(); }
      catch (Exception e) { System.out.println("Study 2 stopped: " + e.getMessage()); }
    }
    if (RUN_STUDY3) {
      System.out.println("Running Study 3 (continuation in eps) ...");
      try { model.sol("sol3").runAll(); }
      catch (Exception e) {
        System.out.println("Study 3 stopped (extinction reached?): " + e.getMessage());
      }
    }
  }

  // =========================================================================
  //  RESULTS
  // =========================================================================
  public static void results(Model model) {
    String[] dsets = {"dTime", "dA", "dEps"};
    String[] names = {"Time", "A", "eps"};

    for (int k = 0; k < 3; k++) {
      String ds = dsets[k];
      // Reaction rate (normalised by its maximum), cf. Figs 5, 8, 9, 11
      String pg = "pgOm" + names[k];
      model.result().create(pg, "PlotGroup2D");
      model.result(pg).label("Reaction rate omega/max(omega) - " + names[k]);
      model.result(pg).set("data", ds);
      model.result(pg).create("surf1", "Surface");
      model.result(pg).feature("surf1").set("expr", "omN");
      model.result(pg).feature("surf1").set("colortable", "Rainbow");

      // Temperature, cf. Fig. 5 (right)
      String pgT = "pgT" + names[k];
      model.result().create(pgT, "PlotGroup2D");
      model.result(pgT).label("Temperature theta - " + names[k]);
      model.result(pgT).set("data", ds);
      model.result(pgT).create("surf1", "Surface");
      model.result(pgT).feature("surf1").set("expr", "theta");
      model.result(pgT).feature("surf1").set("colortable", "Rainbow");
      model.result(pgT).create("con1", "Contour");
      model.result(pgT).feature("con1").set("expr", "omN");
      model.result(pgT).feature("con1").set("number", "5");
      model.result(pgT).feature("con1").set("coloring", "uniform");
      model.result(pgT).feature("con1").set("color", "white");

      // Global quantities: V, U = V+u(y*), asymptotic V, omega_max
      String gev = "gev" + names[k];
      String tbl = "tbl" + names[k];
      model.result().table().create(tbl, "Table");
      model.result().numerical().create(gev, "EvalGlobal");
      model.result().numerical(gev).set("data", ds);
      model.result().numerical(gev).set("expr", new String[]{
          "Vf",
          "Vf+A*(1-((1-Sst)/(1+Sst)+ystar/Ze)^2)",
          "V_asym",
          "maxop1(om)",
          "pin(theta)"});
      model.result().numerical(gev).set("descr", new String[]{
          "Flame speed V",
          "Propagation speed U = V + u(y*)",
          "Asymptotic V, eq.(17)",
          "max(omega)",
          "theta at pinning point"});
      model.result().numerical(gev).set("table", tbl);

      String exp = "exp" + names[k];
      model.result().export().create(exp, "Table");
      model.result().export(exp).set("table", tbl);
      model.result().export(exp).set("filename", "results_" + names[k] + ".txt");
    }
    // evaluate and export only the studies that were solved
    boolean[] solved = {RUN_STUDY1, RUN_STUDY2, RUN_STUDY3};
    for (int k = 0; k < 3; k++) {
      if (!solved[k]) continue;
      try {
        model.result().numerical("gev" + names[k]).setResult();
        model.result().export("exp" + names[k]).run();
      } catch (Exception e) {
        System.out.println("Evaluation for " + names[k] + " skipped: " + e.getMessage());
      }
    }

    // Field maps (omega/max(omega) and theta) on a regular grid for Fig. 5/9-style plots.
    // Exported for selected solutions of Study 2 (A = 0, 3, 5, 10) and Study 3.
    if (RUN_STUDY2) fieldExport(model, "fldA",   "dA",   "fields_A.txt",   "1,6,8,13");
    if (RUN_STUDY3) fieldExport(model, "fldEps", "dEps", "fields_eps.txt", null);

    // V versus A (Fig. 3) and U versus eps (Fig. 6) as 1D plots from tables
    model.result().create("pgVA", "PlotGroup1D");
    model.result("pgVA").label("Flame speed V versus A (Fig. 3)");
    model.result("pgVA").set("data", "dA");
    model.result("pgVA").create("glob1", "Global");
    model.result("pgVA").feature("glob1").set("expr", new String[]{"Vf", "V_asym"});
    model.result("pgVA").feature("glob1").set("descr", new String[]{"Numerical", "Asymptotic"});

    model.result().create("pgUe", "PlotGroup1D");
    model.result("pgUe").label("Propagation speed U versus eps (Fig. 6)");
    model.result("pgUe").set("data", "dEps");
    model.result("pgUe").create("glob1", "Global");
    model.result("pgUe").feature("glob1").set("expr",
        new String[]{"Vf+A*(1-((1-Sst)/(1+Sst)+ystar/Ze)^2)"});
    model.result("pgUe").feature("glob1").set("descr", new String[]{"U = V + u(y*)"});
  }

  // =========================================================================
  //  HELPERS
  // =========================================================================
  /** Export omN and theta on the grid x in [-5,10], y in [-4,4] (step 0.04). */
  static void fieldExport(Model model, String tag, String dset, String file, String indices) {
    try {
      model.result().export().create(tag, "Data");
      model.result().export(tag).set("data", dset);
      model.result().export(tag).set("expr", new String[]{"omN", "theta"});
      model.result().export(tag).set("descr", new String[]{"omega/max(omega)", "theta"});
      model.result().export(tag).set("location", "grid");
      model.result().export(tag).set("gridx2", "range(-5,0.04,10)");
      model.result().export(tag).set("gridy2", "range(ypin-4,0.04,ypin+4)");
      model.result().export(tag).set("filename", file);
      boolean done = false;
      if (indices != null) {
        try {   // only the selected parameter values
          model.result().export(tag).set("looplevelinput", new String[]{"manualindices"});
          model.result().export(tag).set("looplevelindices", new String[]{indices});
          model.result().export(tag).run();
          done = true;
        } catch (Exception e) {
          System.out.println("Selected-value export failed, exporting all values: " + e.getMessage());
          try { model.result().export(tag).set("looplevelinput", new String[]{"all"}); }
          catch (Exception e2) { /* keep default */ }
        }
      }
      if (!done) model.result().export(tag).run();
      System.out.println("Wrote " + file);
    } catch (Exception e) {
      System.out.println("Field export " + file + " failed: " + e.getMessage());
    }
  }

  /** Component-level box selection (expressions may contain parameters). */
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

  static void initFromStudy(StudyFeature f, String study) {
    trySet(f, "useinitsol", "on");
    trySet(f, "initmethod", "sol");
    trySet(f, "initstudy",  study);
    trySet(f, "solnum",     "last");
  }

  static void auxSweep(StudyFeature f, String par, String list) {
    f.set("useparam", "on");
    f.set("sweeptype", "filled");
    f.set("pname",    new String[]{par});
    f.set("plistarr", new String[]{list});
    f.set("punit",    new String[]{""});
    trySet(f, "pcontinuationmode", "manual");   // continuation on the swept parameter
    trySet(f, "pcontinuation",     par);
  }
}
