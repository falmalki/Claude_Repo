"""
make_paper_figures.py - rebuild the figures of Al-Malki & Daou (2013) from the
COMSOL runs produced by run_paper.ps1 / TripleFlamePaper.java.

    python make_paper_figures.py [runs_dir] [out_dir]      (defaults: runs, paper_figures)

Each figure is drawn from whichever cases are present, so it can be rerun as
cases finish. Figs 13 and 14 are analytical (Section 4.5) and need no runs.
Requires numpy, scipy, matplotlib.
"""
import glob
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_bvp

# ---------------------------------------------------------------- style
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17",
          "#6a4ce2", "#ec4647"]                     # categorical slots, fixed order
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "legend.frameon": False,
    "lines.linewidth": 1.6, "lines.markersize": 5,
})
BETA, ALPHA = 10.0, 0.85
COLS = ["A", "eps", "Ze", "S", "V", "U", "Vasym", "ommax", "thpin"]


# ---------------------------------------------------------------- planar flame
def planar_SL(beta=BETA, alpha=ALPHA):
    """Numerical S_L0 of the stoichiometric planar flame (Le = 1), same units."""
    k = beta ** 3 / 4
    om = lambda th: k * np.clip(1 - th, 0, None) ** 2 * np.exp(
        np.minimum(beta * (th - 1) / (1 + alpha * (th - 1)), 50))
    f = lambda x, y, p: np.vstack([y[1], p[0] * y[1] - om(y[0])])
    bc = lambda ya, yb, p: np.array([ya[0] - 1e-3, ya[1] - p[0] * ya[0], yb[1]])
    x = np.linspace(-15, 25, 4001)
    th = 1e-3 + (1 - 1e-3) * 0.5 * (1 + np.tanh((x + 8) / 1.0))
    s = solve_bvp(f, bc, x, np.vstack([th, np.gradient(th, x)]), p=[0.8],
                  tol=1e-8, max_nodes=200000)
    return float(s.p[0])


# ---------------------------------------------------------------- loading
def load_table(path):
    rows = [list(map(float, ln.split())) for ln in open(path)
            if ln.strip() and not ln.lstrip().startswith("%")]
    if not rows:
        return None
    d = np.array(rows)[:, -len(COLS):]                # last 9 columns = expressions
    return {c: d[:, i] for i, c in enumerate(COLS)}


def table(runs, case, step):
    p = os.path.join(runs, case, f"{case}__{step}.txt")
    return load_table(p) if os.path.exists(p) else None


def joined(runs, case, steps, key):
    """Concatenate several steps of a case, sorted by 'key', duplicates removed."""
    parts = [t for t in (table(runs, case, s) for s in steps) if t is not None]
    if not parts:
        return None
    d = {c: np.concatenate([t[c] for t in parts]) for c in COLS}
    _, idx = np.unique(np.round(d[key], 6), return_index=True)
    return {c: d[c][idx] for c in COLS}


def load_fields(path):
    """COMSOL 'Data' grid export -> x, y, list of (expr, {par: value}, 2D array)."""
    header, rows = "", []
    for ln in open(path):
        if ln.lstrip().startswith("%"):
            header = ln
        elif ln.strip():
            rows.append([float(v) if v.lower() != "nan" else np.nan for v in ln.split()])
    d = np.array(rows)
    labels = [l for l in re.split(r"\s{2,}", header.lstrip("% ").strip()) if l][2:]
    x, y = np.unique(d[:, 0]), np.unique(d[:, 1])
    ix, iy = np.searchsorted(x, d[:, 0]), np.searchsorted(y, d[:, 1])
    out = []
    for j, lab in enumerate(labels[: d.shape[1] - 2]):
        name = lab.split()[0]
        pars = {k: float(v) for k, v in re.findall(r"(\w+)=([-+0-9.eE]+)", lab)}
        F = np.full((len(y), len(x)), np.nan)
        F[iy, ix] = d[:, 2 + j]
        out.append((name, pars, F))
    return x, y, out


def field(runs, case, step, name, par, value):
    p = os.path.join(runs, case, f"{case}__{step}__fields.txt")
    if not os.path.exists(p):
        return None
    x, y, fl = load_fields(p)
    for n, pars, F in fl:
        if n == name and abs(pars.get(par, np.nan) - value) < 1e-6:
            return x, y, F
    return None


def save(fig, out, name):
    fig.tight_layout()
    fig.savefig(os.path.join(out, name), dpi=200)
    plt.close(fig)
    print("wrote", name)


def note_missing(ax, what):
    ax.text(0.5, 0.5, f"not computed yet:\n{what}", transform=ax.transAxes,
            ha="center", va="center", color=INK2, fontsize=9)


# ---------------------------------------------------------------- figures
def fig3(runs, out, SL0):
    d = joined(runs, "A_eps0.1", ["Am", "Ap"], "A")
    fig, ax = plt.subplots(figsize=(5.4, 4.4))
    A = np.linspace(-5, 5, 2)
    ax.plot(A, 1 - A - 0.1 / np.sqrt(2), color=INK, lw=1.4, label="Asymptotics, eq. (18)")
    if d is not None:
        ax.plot(d["A"] / SL0, d["V"] / SL0, ls="none", marker="s", mfc="none",
                mec=SERIES[0], mew=1.4, ms=7, label=r"Numerical (rescaled by $S_L^0$)")
        ax.plot(d["A"], d["V"], color=SERIES[1], marker="o", label="Numerical")
    else:
        note_missing(ax, "case A_eps0.1")
    ax.set(xlabel="Flow intensity, A", ylabel="Flame speed, V")
    ax.set_title(r"Fig. 3  V versus A, $\varepsilon$ = 0.1  "
                 f"($S_L^0$ = {SL0:.4f})", loc="left", fontsize=10)
    ax.legend()
    save(fig, out, "fig03_V_vs_A_eps0.1.png")


def eps_curve(runs, a):
    return joined(runs, f"eps_A{a:g}", ["Ed", "Eu"], "eps")


def fig4(runs, out, SL0):
    fig, axes = plt.subplots(3, 1, figsize=(5.6, 7.2), sharex=True)
    for ax, a in zip(axes, [1, 0, -1]):
        e = np.linspace(0, 3.7, 50)
        ax.plot(e, SL0 - a - SL0 * e / np.sqrt(2), color=SERIES[0],
                label="Asymptotic (rescaled)")
        d = eps_curve(runs, a)
        if d is not None:
            ax.plot(d["eps"], d["V"], color=SERIES[5], marker="o", label="Numerical")
        else:
            note_missing(ax, f"case eps_A{a:g}")
        ax.set_ylabel("V")
        ax.text(0.97, 0.88, f"A = {a}", transform=ax.transAxes, ha="right")
    axes[0].legend(loc="lower left")
    axes[-1].set_xlabel(r"$\varepsilon$")
    axes[0].set_title(r"Fig. 4  V versus $\varepsilon$: numerical and asymptotic",
                      loc="left", fontsize=10)
    save(fig, out, "fig04_V_vs_eps_asym.png")


def fig6_10(runs, out):
    As = [10, 5, 1, 0, -1, -5]
    for key, num, name, lab in [("U", 6, "fig06_U_vs_eps.png", r"$U = V + A$"),
                                ("V", 10, "fig10_V_vs_eps.png", "V")]:
        fig, ax = plt.subplots(figsize=(5.8, 4.6))
        any_ = False
        for i, a in enumerate(As):
            d = eps_curve(runs, a)
            if d is None:
                continue
            any_ = True
            ax.plot(d["eps"], d[key], color=SERIES[i], marker="o", ms=3.5, label=f"A = {a}")
        if key == "U":
            ax.axhline(0, color=INK2, lw=0.9, ls=":")
        if not any_:
            note_missing(ax, "cases eps_A*")
        ax.set(xlabel=r"$\varepsilon$", ylabel=lab)
        ax.set_title(f"Fig. {num}  {lab} versus " + r"$\varepsilon$", loc="left", fontsize=10)
        if any_:
            ax.legend(ncol=2)
        save(fig, out, name)


def fig7(runs, out):
    fig, ax = plt.subplots(figsize=(5.8, 4.6))
    eps_cases = [(0.1, "A_eps0.1", ["Am", "Ap"]), (0.2, "A_eps0.2", ["Am", "Ap"]),
                 (0.5, "A_eps0.5", ["Am", "Ap"]), (1, "A_eps1", ["Am", "Ap"]),
                 (2, "A_eps2", ["Am", "Ap"]), (3, "A_eps3", ["Am", "Ap"]),
                 (3.6, "A_eps3.6", ["Am", "Ap"])]
    any_ = False
    for i, (e, case, steps) in enumerate(eps_cases):
        d = joined(runs, case, steps, "A")
        if d is None:
            continue
        m = (d["A"] >= -5 - 1e-9) & (d["A"] <= 5 + 1e-9)
        any_ = True
        ax.plot(d["A"][m], d["U"][m], color=SERIES[i], marker="o", ms=3.5,
                label=rf"$\varepsilon$ = {e:g}")
    ax.axhline(0, color=INK2, lw=0.9, ls=":")
    if not any_:
        note_missing(ax, "cases A_eps*")
    ax.set(xlabel="Flow amplitude, A", ylabel=r"$U = V + A$")
    ax.set_title("Fig. 7  U versus A", loc="left", fontsize=10)
    if any_:
        ax.legend(ncol=2, fontsize=8.5)
    save(fig, out, "fig07_U_vs_A.png")


def panel(ax, f, cmap, label=None):
    ax.grid(False)
    if f is None:
        note_missing(ax, label or "")
        ax.set_xticks([]); ax.set_yticks([])
        return
    x, y, F = f
    ax.imshow(F, origin="lower", extent=[x[0], x[-1], y[0], y[-1]], cmap=cmap,
              vmin=0, vmax=1, aspect="auto", interpolation="bilinear")
    ax.spines[:].set_visible(False)


def tag(ax, text):
    ax.text(0.97, 0.92, text, transform=ax.transAxes, ha="right", va="top",
            fontsize=8.5, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.2))


def colorbars(fig, axes_cols, cmaps):
    for axs, cm in zip(axes_cols, cmaps):
        fig.colorbar(plt.cm.ScalarMappable(cmap=cm), ax=axs, shrink=0.5, pad=0.02, aspect=30)


def fig5(runs, out):
    rows = [(10, "Ap"), (5, "Ap"), (3, "Ap"), (0, "Ap"), (-5, "Am")]
    fig, axes = plt.subplots(len(rows), 2, figsize=(8.6, 9), sharex=True, sharey=True)
    for i, (a, st) in enumerate(rows):
        for j, (nm, cm) in enumerate([("omN", "Blues"), ("theta", "Oranges")]):
            f = field(runs, "A_eps0.2", st, nm, "A", a)
            panel(axes[i, j], f, cm, f"A_eps0.2, A = {a}")
            tag(axes[i, j], f"A = {a}" + (_vlabel(runs, "A_eps0.2", st, "A", a) if j == 0 else ""))
    axes[0, 0].set_title(r"$\omega/\omega_{max}$", loc="left", fontsize=10)
    axes[0, 1].set_title(r"$\theta$", loc="left", fontsize=10)
    fig.suptitle(r"Fig. 5  Reaction rate and temperature, $\varepsilon$ = 0.2",
                 x=0.02, ha="left", fontsize=10)
    fig.tight_layout()
    colorbars(fig, [axes[:, 0], axes[:, 1]], ["Blues", "Oranges"])
    fig.savefig(os.path.join(out, "fig05_fields_eps0.2.png"), dpi=200)
    plt.close(fig)
    print("wrote fig05_fields_eps0.2.png")


def _vlabel(runs, case, step, par, val):
    t = table(runs, case, step)
    if t is None:
        return ""
    k = np.where(np.abs(t[par] - val) < 1e-6)[0]
    return f",  V = {t['V'][k[0]]:.2f}" if len(k) else ""


def omega_grid(runs, out, cells, nrow, ncol, fname, title, figsize, rowlab=None, collab=None):
    fig, axes = plt.subplots(nrow, ncol, figsize=figsize, sharex=True, sharey=True,
                             squeeze=False)
    for (i, j), (case, step, par, val, txt) in cells.items():
        f = field(runs, case, step, "omN", par, val)
        panel(axes[i, j], f, "Blues", f"{case}")
        tag(axes[i, j], txt)
    if collab:
        for j, t in enumerate(collab):
            axes[0, j].set_title(t, fontsize=10)
    if rowlab:
        for i, t in enumerate(rowlab):
            axes[i, 0].set_ylabel(t, fontsize=10)
    fig.suptitle(title, x=0.02, ha="left", fontsize=10)
    fig.tight_layout()
    colorbars(fig, [axes], ["Blues"])
    fig.savefig(os.path.join(out, fname), dpi=200)
    plt.close(fig)
    print("wrote", fname)


def fig8(runs, out):
    cells = {}
    for i, b in enumerate([10, 15, 20, 25]):
        case = "A_eps0.2" if b == 10 else f"beta{b}"
        cells[(i, 0)] = (case, "Ap", "A", 10, rf"$\beta$ = {b}")
    omega_grid(runs, out, cells, 4, 1, "fig08_beta_A10.png",
               r"Fig. 8  $\omega/\omega_{max}$ for A = 10, $\varepsilon$ = 0.2", (5.2, 8))


def fig9(runs, out):
    As, Es = [-5, -1, 0, 1, 5, 10], [0.1, 1, 2.4, 3.5]
    cells = {}
    for i, a in enumerate(As):
        for j, e in enumerate(Es):
            cells[(i, j)] = (f"eps_A{a:g}", "Ed" if e == 0.1 else "Eu", "eps", e, "")
    omega_grid(runs, out, cells, len(As), len(Es), "fig09_eps_A_grid.png",
               r"Fig. 9  $\omega/\omega_{max}$ for selected $\varepsilon$ (columns) and A (rows)",
               (11, 10), rowlab=[f"A = {a}" for a in As],
               collab=[rf"$\varepsilon$ = {e:g}" for e in Es])


def fig11(runs, out):
    left, right = [10, 5, 3, 2, 1, 0], [-10, -5, -3, -2, -1]
    cells = {}
    for i, a in enumerate(left):
        cells[(i, 0)] = ("S2", "Ap", "A", a, f"A = {a}")
    for i, a in enumerate(right):
        cells[(i, 1)] = ("S2", "Am", "A", a, f"A = {a}")
    omega_grid(runs, out, cells, 6, 2, "fig11_S2.png",
               r"Fig. 11  $\omega/\omega_{max}$, S = 2, $\varepsilon$ = 0.2", (9, 10))


def fig12(runs, out):
    cells = {}
    for i, b in enumerate([10, 20, 30]):
        case = "S2" if b == 10 else f"S2_beta{b}"
        cells[(i, 0)] = (case, "Ap", "A", 5, rf"$\beta$ = {b}")
        cells[(i, 1)] = (case, "Am", "A", -5, rf"$\beta$ = {b}")
    omega_grid(runs, out, cells, 3, 2, "fig12_S2_beta.png",
               r"Fig. 12  $\omega/\omega_{max}$, S = 2, $\varepsilon$ = 0.2", (9, 6.5),
               collab=["A = 5", "A = -5"])


# ---------------------------------------------------------------- analytical (S = 2)
def SLo(y, S=2.0):
    return np.sqrt(1 + (S + 1) ** 2 / (4 * S) * np.abs(y)) * np.exp(
        ((S ** 2 - 1) * y - (S + 1) ** 2 * np.abs(y)) / (8 * S))


def u_flow(y, A, S=2.0, beta=BETA):
    return A * (1 - ((1 - S) / (1 + S) + y / beta) ** 2)


def fig13(out):
    y = np.linspace(-3.5, 2.5, 60001)
    Amax, Amin = [], []
    for A in np.linspace(-8.5, 5, 1351):
        F = SLo(y) - u_flow(y, A)
        dF = np.diff(F)
        k = np.where(np.sign(dF[:-1]) != np.sign(dF[1:]))[0] + 1
        for i in k:
            (Amax if dF[i - 1] > 0 else Amin).append((A, y[i]))
    Amax, Amin = np.array(Amax), np.array(Amin)
    # turning point: F'(y) = F''(y) = 0 (y < 0 branch, where |y| = -y is smooth)
    from scipy.optimize import fsolve
    def eqs(v):
        A, yy = v; h = 1e-4
        F = lambda z: SLo(z) - u_flow(z, A)
        return [(F(yy + h) - F(yy - h)) / (2 * h),
                (F(yy + h) - 2 * F(yy) + F(yy - h)) / h ** 2]
    m = fsolve(eqs, Amax[np.argmax(Amax[:, 0])], xtol=1e-12)
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    ax.plot(Amax[:, 0], Amax[:, 1], ls="none", marker=".", ms=1.5, color=SERIES[7],
            label=r"$y^*$ (maximum of $S_{Lo}-u$)")
    mm = Amin[(Amin[:, 1] < 0.0) & (Amin[:, 1] > -3.2)]
    ax.plot(mm[:, 0], mm[:, 1], ls="none", marker=".", ms=1.5, color=SERIES[0],
            label="minimum of $S_{Lo}-u$")
    ax.plot(*m, marker="o", mfc="none", mec=INK, ms=8)
    ax.annotate(f"turning point\n(A, y*) = ({m[0]:.2f}, {m[1]:.3f})", m,
                xytext=(-120, -40), textcoords="offset points", fontsize=9,
                arrowprops=dict(arrowstyle="-", color=INK2))
    ax.axhline(0, color=INK2, lw=0.8); ax.axvline(0, color=INK2, lw=0.8)
    ax.set(xlabel="Flow amplitude, A", ylabel="y*", xlim=(-8.5, 5), ylim=(-3, 2.3))
    ax.set_title(r"Fig. 13  Leading edge $y^*$ versus A (S = 2, $\beta$ = 10), eq. (21)",
                 loc="left", fontsize=10)
    ax.legend(loc="upper right", markerscale=8)
    save(fig, out, "fig13_ystar_vs_A.png")
    return m


def fig14(out):
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    y = np.linspace(-3.5, 2.5, 60001)
    for i, A in enumerate([4.37, 3, 2, 0, -3]):
        F = SLo(y) - u_flow(y, A)
        dF = np.diff(F)
        loc = [k for k in range(1, len(dF)) if dF[k - 1] > 0 >= dF[k]]   # interior maxima
        ys = y[max(loc, key=lambda k: F[k])]
        for sgn in (1, -1):
            yy = np.linspace(ys, 5.0 * sgn, 20001)
            rhs = ((SLo(ys) + u_flow(yy, A) - u_flow(ys, A)) / SLo(yy)) ** 2 - 1
            stop = np.argmax(rhs < -1e-12) if np.any(rhs[1:] < -1e-12) else len(yy)
            yy, rhs = yy[:stop], np.clip(rhs[:stop], 0, None)
            x = np.concatenate([[0], np.cumsum(np.sqrt(rhs[1:]) * np.abs(np.diff(yy)))])
            ax.plot(x, yy, color=SERIES[i], label=f"A = {A:g}" if sgn == 1 else None)
            if stop < 20001 and x[-1] < 10:
                ax.plot(x[-1], yy[-1], marker="o", mfc="white", mec=INK, ms=7)
    ax.set(xlabel="x", ylabel="y", xlim=(-0.3, 10), ylim=(-5, 5))
    ax.set_title(r"Fig. 14  Front shape $x = f_0(y)$, eq. (10), S = 2; circles = flame tips",
                 loc="left", fontsize=10)
    ax.legend(ncol=2, fontsize=8.5)
    save(fig, out, "fig14_front_shapes.png")


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    out = sys.argv[2] if len(sys.argv) > 2 else "paper_figures"
    os.makedirs(out, exist_ok=True)
    SL0 = planar_SL()
    print(f"planar S_L0 (beta={BETA}, alpha={ALPHA}) = {SL0:.5f}")
    print("cases found:", sorted(os.path.basename(p) for p in glob.glob(os.path.join(runs, "*"))))
    fig3(runs, out, SL0); fig4(runs, out, SL0); fig5(runs, out); fig6_10(runs, out)
    fig7(runs, out); fig8(runs, out); fig9(runs, out); fig11(runs, out); fig12(runs, out)
    m = fig13(out); fig14(out)
    print(f"Fig. 13 turning point: A = {m[0]:.3f}, y* = {m[1]:.3f}  (paper: 4.37, -0.510)")


if __name__ == "__main__":
    main()
