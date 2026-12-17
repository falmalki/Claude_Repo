"""
make_figures.py - plots for the COMSOL triple-flame / Poiseuille runs.

Usage:
    python make_figures.py results/run1_default  [figures_dir]

Reads whichever COMSOL tables exist in the run folder:
    results_Time.txt  (Study 1)  -> fig_startup.png
    results_A.txt     (Study 2)  -> fig_V_vs_A.png, fig_U_vs_A.png
    results_eps.txt   (Study 3)  -> fig_V_vs_eps.png, fig_U_vs_eps.png
    fields_A.txt / fields_eps.txt (grid exports) -> fig_fields_A.png / fig_fields_eps.png
Each table has columns: parameter, V, U=V+u(y*), V_asym (eq. 17), max(omega), theta_pin.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# ---- palette: validated categorical slots 1-3 (light), text inks, surface
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"

# Paper values (Al-Malki & Daou 2013), beta=10, alpha=0.85, S=1, Le=1, eps=0.2.
# Fig. 5 labels; the A=0 label "-0.67" is taken as +0.67 (cf. Figs. 6 and 10).
PAPER_V_EPS02 = {-5: 5.66, 0: 0.67, 3: -2.29, 5: -4.24, 10: -8.95}

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "legend.frameon": False, "figure.facecolor": SURF, "axes.facecolor": SURF,
    "lines.linewidth": 1.6, "lines.markersize": 6,
})


def load(path):
    rows = [list(map(float, ln.split())) for ln in open(path)
            if ln.strip() and not ln.lstrip().startswith("%")]
    return np.array(rows)


def label_end(ax, x, y, text, color_dy=0.0, dx=0.15):
    ax.annotate(text, (x, y), xytext=(6, color_dy), textcoords="offset points",
                va="center", ha="left", color=INK, fontsize=9)


def save(fig, out, name):
    fig.tight_layout()
    path = os.path.join(out, name)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print("wrote", path)


def fig_startup(d, out):
    t, V, th = d[:, 0], d[:, 1], d[:, 5]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    a1.plot(t, V, color=BLUE, marker="o", markersize=3.5)
    a1.set(xlabel="pseudo-time t", ylabel="flame speed V")
    a1.set_title("Study 1: flame speed during start-up", loc="left", fontsize=10)
    a1.annotate(f"V = {V[-1]:.4f}", (t[-1], V[-1]), xytext=(-70, 18),
                textcoords="offset points", fontsize=9)
    a2.axhline(0.5, color=INK2, lw=1, ls="--")
    a2.plot(t, th, color=BLUE, marker="o", markersize=3.5)
    a2.set(xlabel="pseudo-time t", ylabel=r"$\theta$ at pinning point")
    a2.set_title(r"Study 1: pinning condition $\theta(0,y^*) \to 0.5$", loc="left", fontsize=10)
    a2.annotate("target 0.5", (t[-1], 0.5), xytext=(-60, -14),
                textcoords="offset points", fontsize=9, color=INK2)
    save(fig, out, "fig_startup.png")


def fig_vs_param(d, out, pname, pxlabel, paper=None, tag=""):
    p, V, U, Va = d[:, 0], d[:, 1], d[:, 2], d[:, 3]

    # --- V
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    ax.plot(p, Va, color=ORANGE, ls="--", label="Asymptotic, eq. (17)")
    ax.plot(p, V, color=BLUE, marker="o", label="COMSOL (this model)")
    if paper:
        pk = np.array(sorted(paper)); pv = np.array([paper[k] for k in pk])
        ax.plot(pk, pv, ls="none", marker="s", mfc="none", mec=AQUA, mew=1.6,
                markersize=8, label="Paper, Fig. 5")
    ax.set(xlabel=pxlabel, ylabel="flame speed V")
    ax.set_title(f"Flame speed V versus {pname}{tag}", loc="left", fontsize=10)
    ax.legend(loc="best")
    save(fig, out, f"fig_V_vs_{pname}.png")

    # --- deviation from asymptotics (finite-beta offset), where differences are visible
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    ax.axhline(0, color=INK2, lw=0.8)
    ax.plot(p, V - Va, color=BLUE, marker="o", label="COMSOL (this model)")
    if paper:
        pk = np.array(sorted(paper)); pv = np.array([paper[k] for k in pk])
        pa = np.interp(pk, p, Va, left=np.nan, right=np.nan)
        pa = np.where(np.isnan(pa), Va[0] + (Va[-1]-Va[0])/(p[-1]-p[0])*(pk-p[0]), pa)
        ax.plot(pk, pv - pa, ls="none", marker="s", mfc="none", mec=AQUA, mew=1.6,
                markersize=8, label="Paper, Fig. 5")
    ax.set(xlabel=pxlabel, ylabel=r"$V - V_{\mathrm{asym}}$")
    ax.set_title(f"Departure from asymptotic eq. (17) versus {pname}{tag}",
                 loc="left", fontsize=10)
    ax.legend(loc="best")
    save(fig, out, f"fig_dV_vs_{pname}.png")

    # --- U = V + u(y*)
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    ax.plot(p, U, color=BLUE, marker="o", label="COMSOL (this model)")
    if paper:
        pk = np.array(sorted(paper)); pu = np.array([paper[k] + k for k in pk])
        ax.plot(pk, pu, ls="none", marker="s", mfc="none", mec=AQUA, mew=1.6,
                markersize=8, label="Paper, Fig. 5 (V+A)")
    ax.plot(p, Va + (U - V), color=ORANGE, ls="--", label="Asymptotic, eq. (17)")
    ax.set(xlabel=pxlabel, ylabel=r"propagation speed $U = V + u(y^*)$")
    ax.set_title(f"Propagation speed U versus {pname}{tag}", loc="left", fontsize=10)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.legend(loc="best")
    save(fig, out, f"fig_U_vs_{pname}.png")


def load_fields(path):
    """Parse a COMSOL 'Data' export on a regular grid.
    Returns x (1D), y (1D), {param_value: {"omN": 2D, "theta": 2D}}."""
    import re
    header, rows = "", []
    for ln in open(path):
        if ln.lstrip().startswith("%"):
            header = ln
        elif ln.strip():
            rows.append([float(v) if v.lower() != "nan" else np.nan for v in ln.split()])
    d = np.array(rows)
    cols = re.findall(r"(omN|theta)\b[^@%]*?@\s*\w+\s*=\s*([-+0-9.eE]+)", header)
    if not cols:                                  # single solution
        cols = [(n, "nan") for n in re.findall(r"\b(omN|theta)\b", header)]
    x, y = np.unique(d[:, 0]), np.unique(d[:, 1])
    ix = np.searchsorted(x, d[:, 0]); iy = np.searchsorted(y, d[:, 1])
    out = {}
    for j, (name, pv) in enumerate(cols):
        F = np.full((len(y), len(x)), np.nan)
        F[iy, ix] = d[:, 2 + j]
        out.setdefault(float(pv), {})[name] = F
    return x, y, out


def fig_fields(path, out, pname, plabel):
    x, y, F = load_fields(path)
    keys = sorted(F, reverse=True)
    n = len(keys)
    fig, axes = plt.subplots(n, 2, figsize=(9, 1.75 * n + 0.9), squeeze=False,
                             sharex=True, sharey=True)
    ext = [x[0], x[-1], y[0], y[-1]]
    for i, k in enumerate(keys):
        for j, (name, cmap, lab) in enumerate([("omN", "Blues", r"$\omega/\omega_{max}$"),
                                                ("theta", "Oranges", r"$\theta$")]):
            ax = axes[i, j]
            ax.grid(False)
            im = ax.imshow(F[k][name], origin="lower", extent=ext, cmap=cmap,
                           vmin=0, vmax=1, aspect="auto", interpolation="bilinear")
            ax.text(0.98, 0.9, f"{plabel} = {k:g}", transform=ax.transAxes,
                    ha="right", va="top", fontsize=9, color=INK,
                    bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
            if i == 0:
                ax.set_title(lab, loc="left", fontsize=10)
            if i == n - 1:
                ax.set_xlabel("x")
            if j == 0:
                ax.set_ylabel("y")
        for sp in axes[i].flat:
            sp.spines[:].set_visible(False)
    fig.tight_layout()
    for j, cmap in enumerate(["Blues", "Oranges"]):
        fig.colorbar(plt.cm.ScalarMappable(cmap=cmap), ax=axes[:, j], shrink=0.6,
                     pad=0.02, aspect=30)
    path_out = os.path.join(out, f"fig_fields_{pname}.png")
    fig.savefig(path_out, dpi=200)
    plt.close(fig)
    print("wrote", path_out)


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "results/run1_default"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join("figures", os.path.basename(run))
    os.makedirs(out, exist_ok=True)
    f = lambda n: os.path.join(run, n)
    if os.path.exists(f("results_Time.txt")):
        fig_startup(load(f("results_Time.txt")), out)
    if os.path.exists(f("results_A.txt")):
        fig_vs_param(load(f("results_A.txt")), out, "A", "flow amplitude A",
                     paper=PAPER_V_EPS02, tag=r"  ($\varepsilon$ = 0.2)")
    if os.path.exists(f("results_eps.txt")):
        fig_vs_param(load(f("results_eps.txt")), out, "eps",
                     r"flame thickness $\varepsilon$")
    if os.path.exists(f("fields_A.txt")):
        fig_fields(f("fields_A.txt"), out, "A", "A")
    if os.path.exists(f("fields_eps.txt")):
        fig_fields(f("fields_eps.txt"), out, "eps", r"$\varepsilon$")


if __name__ == "__main__":
    main()
