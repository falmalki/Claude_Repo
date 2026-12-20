"""
make_stability_figures.py - analyse the stability tests written by the stab_*
cases of TripleFlamePaper.java.

    python make_stability_figures.py [runs_dir] [out_dir]   (defaults: runs, stability_figures)

For every test point (<CASE>__stab_<step>_<value>__*.txt) it reports:
  * eigenvalue test: COMSOL eigenvalues lambda, perturbations ~ exp(-lambda t),
    growth rate sigma = -Re(lambda). The eigenvalue closest to 0 is the neutral
    translation mode (V is held fixed); its presence shows the linearisation
    point was the steady flame. sigma_lead = largest sigma of the other modes.
  * perturbation test: V(t) after the hot-spot pulse; an exponential fit of the
    envelope of |V - V_steady| gives sigma_pert (< 0: the kick dies out).
  * whether both tests agree.
Writes stability_summary.csv and figures.
"""
import csv
import glob
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17",
          "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "legend.frameon": False,
    "lines.linewidth": 1.6, "lines.markersize": 5,
})
TOL_TRANSLATION = 1e-3   # |lambda| below this: translation (neutral) mode. A true translation
                         # mode sits at ~1e-6; slow physical modes (0.006 at A = 10) must not count
TOL_SIGMA = 1e-3         # sigma above this: growing mode
PULSE_END = 1.0          # the hot spot is on for 0 < t < 1 (Java: first kick study)
NAME = re.compile(r"(?P<case>.+?)__stab_(?P<step>[^_]+)_(?P<val>-?[0-9.]+)__(?P<kind>eiginit|eigpin|eig|pert|modes)\.txt$")
PAR = {"Ap": "A", "Am": "A", "Eu": "eps", "Ed": "eps", "E": "eps", "A": "A"}


def _num(tok):
    try:
        return float(tok)
    except ValueError:      # e.g. the complex "Eigenvalue" column: 0.21-0.19i
        return np.nan


def rows(path):
    return np.array([[_num(t) for t in ln.split()] for ln in open(path)
                     if ln.strip() and not ln.lstrip().startswith("%")])


def verdict(sig):
    if not np.isfinite(sig):
        return "unknown"
    return "UNSTABLE" if sig > TOL_SIGMA else ("stable" if sig < -TOL_SIGMA else "marginal")


def eig_analysis(path):
    d = rows(path)
    if d.size == 0:
        return None
    lam = d[:, -5] + 1j * d[:, -4]
    order = np.argsort(np.abs(lam))
    lam = lam[order]
    amp = d[order, -2]                # mode amplitude at the pinning point / its maximum
    tr = 0 if abs(lam[0]) < TOL_TRANSLATION else None
    others = lam[1:] if tr is not None else lam
    sig = -others.real
    k = int(np.argmax(sig)) if len(sig) else None
    n_grow = int(np.sum(sig > TOL_SIGMA))
    return {
        "lam": lam, "amp": amp, "translation": lam[0] if tr is not None else None,
        "sigma_lead": float(sig[k]) if k is not None else np.nan,
        "omega_lead": float(abs(others[k].imag)) if k is not None else np.nan,
        "n_growing": n_grow, "n": len(lam),
        # most modes growing means the sign convention is not what we assume
        "sign_suspect": n_grow > len(others) / 2,
    }


def pert_analysis(path):
    d = rows(path)
    if d.size == 0 or len(d) < 10:
        return None
    t, V, th, om = d[:, -4], d[:, -3], d[:, -2], d[:, -1]
    fixedV = np.ptp(V) < 1e-9 * max(abs(V[0]), 1.0)   # stab_diag: kick run with V held fixed
    drift = np.nan
    if fixedV:
        # V cannot respond, so the flame is free to move: follow theta at the pinning point.
        # A neutral translation mode leaves a permanent offset (the drift); the other
        # modes decay onto it, so fit the decay of theta_pin about its final value.
        drift = float(th[-1] - th[0])
        cut = t <= t[0] + 0.8 * (t[-1] - t[0])
        t, V, th, om = t[cut], V[cut], th[cut], om[cut]
        dV = th - (th[0] + drift)
    else:
        dV = V - V[0]                 # V[0] is the steady flame speed
    m = t > PULSE_END + 0.5           # free evolution after the pulse
    tt, a = t[m], np.abs(dV[m])
    if len(a) < 5:        # no free evolution recorded (e.g. only the kick was saved)
        return {"t": t, "V": V, "th": th, "om": om, "sigma_pert": np.nan,
                "oscillatory": False, "kick": float(np.abs(dV).max()),
                "fixedV": fixedV, "drift": drift}
    # envelope = local maxima of |dV| (oscillatory response) or |dV| itself (monotone)
    pk = [i for i in range(1, len(a) - 1) if a[i] >= a[i - 1] and a[i] > a[i + 1]]
    if len(pk) >= 3:
        et, ev = tt[pk], a[pk]
    else:
        ok = a > 1e-10 * max(a.max(), 1e-300)
        et, ev = tt[ok], a[ok]
    sigma = np.polyfit(et, np.log(ev), 1)[0] if len(ev) >= 3 else np.nan
    nz = dV[m][np.abs(dV[m]) > 1e-3 * max(a.max(), 1e-300)]
    sign_changes = int(np.sum(np.diff(np.sign(nz)) != 0))
    return {"t": t, "V": V, "th": th, "om": om, "sigma_pert": float(sigma),
            "oscillatory": sign_changes >= 4, "kick": float(a.max()),
            "fixedV": fixedV, "drift": drift}


def load_modes(path):
    header, data = "", []
    for ln in open(path):
        if ln.lstrip().startswith("%"):
            header = ln
        elif ln.strip():
            data.append([float(v) if v.lower() != "nan" else np.nan for v in ln.split()])
    d = np.array(data)
    x, y = np.unique(d[:, 0]), np.unique(d[:, 1])
    ix, iy = np.searchsorted(x, d[:, 0]), np.searchsorted(y, d[:, 1])
    modes = []
    for j in range(2, d.shape[1]):
        F = np.full((len(y), len(x)), np.nan)
        F[iy, ix] = d[:, j]
        modes.append(F)
    return x, y, modes


def analyse(runs="runs", out="stability_figures", quiet=False):
    """Analyse every stability point under runs/, write the CSV and figures to out/.
    Returns (pts, summary): pts[(case, step, value)] holds the parsed results."""
    os.makedirs(out, exist_ok=True)
    pts = {}
    for p in glob.glob(os.path.join(runs, "*", "*__stab_*__*.txt")):
        m = NAME.search(os.path.basename(p))
        if m:
            key = (m["case"], m["step"], float(m["val"]))
            pts.setdefault(key, {})[m["kind"]] = p
    if not pts:
        if not quiet:
            print("no stability results found under", runs)
        return pts, []

    summary = []
    for key in sorted(pts):
        case, step, val = key
        e = eig_analysis(pts[key]["eig"]) if "eig" in pts[key] else None
        for v in ("eiginit", "eigpin"):
            if v in pts[key]:
                pts[key][v.upper()] = eig_analysis(pts[key][v])
        q = pert_analysis(pts[key]["pert"]) if "pert" in pts[key] else None
        pts[key]["E"], pts[key]["P"] = e, q
        ve = "" if e is None else verdict(e["sigma_lead"])
        vp = "" if q is None else verdict(q["sigma_pert"])
        summary.append({
            "case": case, "step": step, "parameter": PAR.get(step, "?"), "value": val,
            "translation_lambda": "" if e is None or e["translation"] is None
                                  else f"{e['translation'].real:.2e}{e['translation'].imag:+.2e}i",
            "sigma_lead": "" if e is None else f"{e['sigma_lead']:.4g}",
            "freq_lead": "" if e is None else f"{e['omega_lead']:.4g}",
            "eig_verdict": ve,
            "sigma_pert": "" if q is None else f"{q['sigma_pert']:.4g}",
            "pert_oscillatory": "" if q is None else q["oscillatory"],
            "pert_verdict": vp,
            "agree": "" if not (ve and vp) else ve == vp,
            "notes": "; ".join(n for n in [
                "" if e is None or e["translation"] is not None else
                "no translation mode: check linearisation point",
                "" if e is None or not e["sign_suspect"] else
                "most modes 'grow': eigenvalue sign convention may be reversed",
            ] if n),
        })
    with open(os.path.join(out, "stability_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0]))
        w.writeheader(); w.writerows(summary)
    if not quiet:
        print_table(summary)
        print("\nEigenvalues nearest 0 at each point: sigma = -Re(lambda), f = |Im|, "
              "amp = mode size at the flame tip / its maximum")
        for key in sorted(pts):
            e = pts[key].get("E")
            if e is None:
                continue
            on = [j for j in range(len(e["lam"])) if e["amp"][j] > 1e-3]
            print(f"  {key[0]} {key[1]} {PAR.get(key[1], '?')}={key[2]:g}: {len(e['lam'])} eigenvalues, "
                  f"{len(on)} with amp > 1e-3")
            for j in sorted(range(len(e["lam"])), key=lambda j: -(-e["lam"][j].real))[:3] + on[:5]:
                l = e["lam"][j]
                print(f"      sigma {-l.real:+.4f}  f {abs(l.imag):.4f}  amp {e['amp'][j]:.1e}")
        diag_report(pts)
    make_figures(pts, out, quiet)
    return pts, summary


def diag_report(pts):
    """stab_diag: the same point linearised three ways. If 'steady' and 'init' give the
    same spectrum, COMSOL is not linearising about the steady solution."""
    keys = [k for k in sorted(pts) if "EIGINIT" in pts[k] or "EIGPIN" in pts[k]]
    if not keys:
        return
    print("\nLinearisation diagnosis (stab_diag): 6 eigenvalues nearest 0, sigma = -Re(lambda)")
    for key in keys:
        print(f"  {key[0]} {PAR.get(key[1], '?')}={key[2]:g}")
        rows_ = [("steady (V fixed)", pts[key].get("E")),
                 ("start-up guess", pts[key].get("EIGINIT")),
                 ("pinned (V free)", pts[key].get("EIGPIN"))]
        for label, e in rows_:
            if e is None:
                print(f"    {label:17s} missing")
                continue
            lam = e["lam"][:6]
            print(f"    {label:17s} " + "  ".join(f"{-l.real:+.4f}{'' if abs(l.imag) < 1e-6 else f'±{abs(l.imag):.3f}i'}"
                                                 for l in lam))
        E, I = pts[key].get("E"), pts[key].get("EIGINIT")
        if E is not None and I is not None:
            n = min(len(E["lam"]), len(I["lam"]), 6)
            same = np.allclose(E["lam"][:n], I["lam"][:n], rtol=1e-3, atol=1e-5)
            print("    -> steady and start-up spectra " + ("IDENTICAL: the eigen solve ignores the steady solution"
                                                           if same else "differ: the linearisation point is used"))
            print("    -> translation mode (|lambda| < 1e-3) with V fixed: " +
                  ("found" if E["translation"] is not None else "NOT found"))
        P = pts[key].get("P")
        if P is not None and P.get("fixedV"):
            print(f"    -> kick with V fixed: flame drift theta_pin - 1/2 = {P['drift']:+.3e} "
                  f"(nonzero = neutral translation mode is present), decay rate {P['sigma_pert']:+.4f}")


def print_table(summary):
    print(f"{'case':14s} {'pt':>12s} {'sigma_lead':>11s} {'eig':>9s} {'sigma_pert':>11s} {'pert':>9s} agree")
    for r in summary:
        print(f"{r['case']:14s} {r['parameter']+'='+format(r['value'],'g'):>12s} {r['sigma_lead']:>11s} "
              f"{r['eig_verdict']:>9s} {r['sigma_pert']:>11s} {r['pert_verdict']:>9s} {r['agree']}"
              + (f"   [{r['notes']}]" if r["notes"] else ""))


def make_figures(pts, out, quiet=False):
    for case in sorted({k[0] for k in pts}):
        keys = sorted(k for k in pts if k[0] == case)
        par = PAR.get(keys[0][1], "?")
        lab = lambda k: f"{PAR.get(k[1], '?')} = {k[2]:g}"

        # 1. spectra
        n = len(keys)
        nc = min(n, 3); nr = int(np.ceil(n / nc))
        fig, axes = plt.subplots(nr, nc, figsize=(3.6 * nc, 3.0 * nr), squeeze=False)
        for ax, k in zip(axes.flat, keys):
            e = pts[k]["E"]
            ax.axvline(0, color=INK2, lw=0.9)
            if e is None:
                ax.text(0.5, 0.5, "no eigenvalues", transform=ax.transAxes, ha="center", color=INK2)
            else:
                lam = e["lam"]
                ax.plot(-lam.real, lam.imag, ls="none", marker="o", color=SERIES[0], ms=5)
                if e["translation"] is not None:
                    ax.plot(-e["translation"].real, e["translation"].imag, ls="none", marker="o",
                            mfc="none", mec=SERIES[1], ms=11, mew=1.6)
            ax.set_title(lab(k), loc="left", fontsize=10)
            ax.set_xlabel(r"growth rate $\sigma = -\mathrm{Re}\,\lambda$")
            ax.set_ylabel(r"frequency $\mathrm{Im}\,\lambda$")
        for ax in list(axes.flat)[n:]:
            ax.set_visible(False)
        fig.suptitle(f"{case}: eigenvalues nearest 0 (circled: translation mode). "
                     r"$\sigma > 0$ = unstable", x=0.02, ha="left", fontsize=10)
        fig.tight_layout()
        fig.savefig(os.path.join(out, f"{case}_spectra.png"), dpi=200); plt.close(fig)

        # 2. leading growth rate along the branch, both tests
        fig, ax = plt.subplots(figsize=(5.6, 4.0))
        xs = [k[2] for k in keys]
        se = [pts[k]["E"]["sigma_lead"] if pts[k]["E"] else np.nan for k in keys]
        sp = [pts[k]["P"]["sigma_pert"] if pts[k]["P"] else np.nan for k in keys]
        o = np.argsort(xs)
        ax.axhline(0, color=INK2, lw=0.9)
        ax.plot(np.array(xs)[o], np.array(se)[o], color=SERIES[0], marker="o",
                label="eigenvalue test (leading mode)")
        ax.plot(np.array(xs)[o], np.array(sp)[o], color=SERIES[1], marker="s", ls="--",
                label="perturbation test (envelope fit)")
        ax.set(xlabel=par, ylabel=r"growth rate $\sigma$")
        ax.set_title(f"{case}: stability along the branch (above 0 = unstable)",
                     loc="left", fontsize=10)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(out, f"{case}_growth_rate.png"), dpi=200); plt.close(fig)

        # 3. perturbation responses
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
        for i, k in enumerate(keys[:8]):
            q = pts[k]["P"]
            if q is None:
                continue
            a1.plot(q["t"], q["V"] - q["V"][0], color=SERIES[i], label=lab(k), lw=1.3)
            a2.plot(q["t"], q["om"] / q["om"][0], color=SERIES[i], lw=1.3)
        for a in (a1, a2):
            a.axvspan(0, PULSE_END, color=GRID, lw=0)
        a1.set(xlabel="t", ylabel=r"$V(t) - V_{steady}$")
        a2.set(xlabel="t", ylabel=r"$\omega_{max}(t) / \omega_{max}(0)$")
        a1.set_title(f"{case}: response to the hot-spot kick (grey: pulse)", loc="left", fontsize=10)
        if a1.get_legend_handles_labels()[0]:
            a1.legend(fontsize=8.5, ncol=2)
        fig.tight_layout()
        fig.savefig(os.path.join(out, f"{case}_perturbation.png"), dpi=200); plt.close(fig)

        # 4. leading (non-translation) mode shapes
        mk = [k for k in keys if "modes" in pts[k] and pts[k]["E"]]
        if mk:
            nc = min(len(mk), 3); nr = int(np.ceil(len(mk) / nc))
            fig, axes = plt.subplots(nr, nc, figsize=(3.8 * nc, 2.4 * nr), squeeze=False)
            for ax, k in zip(axes.flat, mk):
                x, y, modes = load_modes(pts[k]["modes"])
                e = pts[k]["E"]
                lam_sorted = e["lam"]
                # modes are stored in COMSOL's order; recover it from the eig table
                d = rows(pts[k]["eig"]); lam_raw = d[:, -5] + 1j * d[:, -4]
                cand = [j for j in range(min(len(modes), len(lam_raw)))
                        if e["translation"] is None or abs(lam_raw[j] - e["translation"]) > 1e-12]
                j = max(cand, key=lambda j: -lam_raw[j].real) if cand else 0
                F = modes[j]; F = F / np.nanmax(np.abs(F))
                ax.grid(False)
                ax.imshow(F, origin="lower", extent=[x[0], x[-1], y[0], y[-1]], cmap="RdBu_r",
                          vmin=-1, vmax=1, aspect="auto")
                ax.set_title(f"{lab(k)}:  " + rf"$\sigma$ = {-lam_raw[j].real:.3g}", loc="left",
                             fontsize=9)
                ax.spines[:].set_visible(False)
            for ax in list(axes.flat)[len(mk):]:
                ax.set_visible(False)
            fig.suptitle(f"{case}: leading mode, Re(theta') (red/blue: opposite signs)",
                         x=0.02, ha="left", fontsize=10)
            fig.tight_layout()
            fig.savefig(os.path.join(out, f"{case}_modes.png"), dpi=200); plt.close(fig)
        if not quiet:
            print("figures for", case)


def main():
    analyse(sys.argv[1] if len(sys.argv) > 1 else "runs",
            sys.argv[2] if len(sys.argv) > 2 else "stability_figures")


if __name__ == "__main__":
    main()
