"""Figures for stability_tutorial.tex (all computed here, nothing hand-drawn)."""
import os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"); os.makedirs(out, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})
C = ["#0b4f8a", "#c1121f", "#2a9d8f", "#e9a03b", "#555"]

def save(fig, name): fig.tight_layout(); fig.savefig(os.path.join(out, name)); plt.close(fig)

# 1. saddle-node: x' = mu - x^2
mu = np.linspace(0, 1, 200); fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.8))
ax[0].plot(mu, np.sqrt(mu), C[0], lw=2, label="stable,  $\\sigma=-2\\sqrt{\\mu}$")
ax[0].plot(mu, -np.sqrt(mu), C[1], lw=2, ls="--", label="unstable,  $\\sigma=+2\\sqrt{\\mu}$")
ax[0].plot(0, 0, "ko"); ax[0].set_xlabel("$\\mu$ (control parameter)"); ax[0].set_ylabel("steady state $x_s$")
ax[0].legend(frameon=False, fontsize=8); ax[0].set_title("Turning point (fold)", fontsize=10)
ax[1].plot(mu, -2*np.sqrt(mu), C[0], lw=2); ax[1].plot(mu, 2*np.sqrt(mu), C[1], lw=2, ls="--"); ax[1].axhline(0, c="k", lw=.6)
ax[1].set_xlabel("$\\mu$"); ax[1].set_ylabel("growth rate $\\sigma$"); ax[1].set_title("One real eigenvalue crosses zero", fontsize=10)
save(fig, "t1_fold.png")

# 2. Hopf: 1-D NEF pulsating root vs l
l = np.linspace(4, 16, 400)
G = (l + 1j*np.sqrt(np.maximum(16*l - l**2, 0)+0j))/8
s = (G**2 - 1)/4
fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.8))
ax[0].plot(l, s.real, C[1], lw=2); ax[0].axhline(0, c="k", lw=.6); ax[0].axvline(4*(1+3**.5), c=C[4], ls=":")
ax[0].set_xlabel("$l=\\beta(Le-1)$"); ax[0].set_ylabel("Re $\\sigma$"); ax[0].set_title("Planar flame, $k=0$", fontsize=10)
ax[0].text(4*(1+3**.5)+.2, s.real.min()*.6, "$l_c=4(1+\\sqrt{3})$", fontsize=8)
ax[1].plot(s.real, s.imag, C[0], lw=2); ax[1].plot(s.real, -s.imag, C[0], lw=2); ax[1].axvline(0, c="k", lw=.6)
ax[1].set_xlabel("Re $\\sigma$"); ax[1].set_ylabel("Im $\\sigma$"); ax[1].set_title("A complex pair crosses (Hopf)", fontsize=10)
save(fig, "t2_hopf.png")

# 3. NEF dispersion curves
def growth(lv, k):
    r = np.roots([2, -(2+lv/2), lv, 2*lv*k*k - lv/2])
    z = [(g*g - 1 - 4*k*k)/4 for g in r if g.real > 1e-9]
    if k == 0: z = [w for w in z if abs(w) > 1e-6] or [0]
    return max(z, key=lambda w: w.real)
k = np.linspace(0, 0.8, 321); fig, ax = plt.subplots(figsize=(5.6, 3.1))
for lv, c, lab in [(-3, C[3], "$l=-3$ (cellular)"), (0, C[4], "$l=0$ ($Le=1$): $\\sigma=-k^2$"), (10, C[0], "$l=10$ ($Le=2,\\ \\beta=10$)"), (11.5, C[1], "$l=11.5$ (pulsating)")]:
    ax.plot(k, [growth(lv, q).real for q in k], c=c, lw=2, label=lab)
ax.axhline(0, c="k", lw=.6); ax.set_ylim(-0.3, 0.15); ax.set_xlabel("transverse wavenumber $k$ (flame units)"); ax.set_ylabel("Re $\\sigma$ (largest)")
ax.legend(frameon=False, fontsize=8); save(fig, "t3_dispersion.png")

# 4. convection-diffusion spectra
fig, ax = plt.subplots(1, 2, figsize=(7.4, 2.9))
V, eps = 0.6794, 0.2
kk = np.linspace(-6, 6, 400); ax[0].plot(-eps*kk**2, -V*kk, C[4], lw=1.5, label="infinite line: $\\sigma=-ik V-\\varepsilon k^2$")
for L, c in [(30, C[0]), (90, C[1])]:
    n = np.arange(1, 8); lam = V**2/(4*eps) + eps*(n*np.pi/L)**2
    ax[0].plot(-lam, 0*lam, "o", c=c, ms=4, label=f"box of length {L}: $\\sigma_n$")
ax[0].axvline(-V**2/(4*eps), c=C[2], ls=":", label="$-V^2/4\\varepsilon=-0.577$")
ax[0].set_xlim(-1.2, 0.1); ax[0].set_ylim(-2, 2); ax[0].set_xlabel("Re $\\sigma$"); ax[0].set_ylabel("Im $\\sigma$"); ax[0].legend(frameon=False, fontsize=7, loc="lower left")
ax[0].set_title("Same operator, different domains", fontsize=10)
A = np.linspace(0, 10, 300); beta = 10
# slowest far-field rate min_y (V+u)^2/4eps, crude V(A) ~ 0.68 - 0.95 A for A>0 (from the paper runs)
Vv = 0.6794 - 0.95*A
y = np.linspace(-beta, beta, 801)
rate = [min((v + a*(1 - (y/beta)**2))**2)/(4*eps) for v, a in zip(Vv, A)]
ax[1].semilogy(A, np.maximum(rate, 1e-4), C[0], lw=2); ax[1].axvline(0.68, c=C[1], ls=":")
ax[1].text(0.8, 1e-3, "near-wall flow\nreverses", fontsize=8, color=C[1])
ax[1].set_xlabel("$A$"); ax[1].set_ylabel("$\\min_y (V+u)^2/4\\varepsilon$"); ax[1].set_title("Far-field decay bound", fontsize=10)
save(fig, "t4_convdiff.png")

# 5. transient growth
t = np.linspace(0, 8, 400); fig, ax = plt.subplots(figsize=(5.6, 2.9))
for c, col in [(0, C[4]), (4, C[0]), (20, C[1])]:
    x2 = np.exp(-2*t); x1 = c*(np.exp(-t) - np.exp(-2*t)); ax.semilogy(t, np.hypot(x1, x2), c=col, lw=2, label=f"$c={c}$")
ax.set_xlabel("$t$"); ax.set_ylabel("$\\|x(t)\\|$, $x(0)=(0,1)$"); ax.legend(frameon=False, fontsize=8)
ax.set_title("$dx/dt=Mx$, $M=[[-1,c],[0,-2]]$: both eigenvalues negative", fontsize=10)
save(fig, "t5_transient.png")

# 6. our results so far
pts = [(-5, -0.3571, None), (0, -0.2832, -0.6108), (5, -0.0099, -0.0875), (10, -0.0064, -0.2267)]
fig, ax = plt.subplots(figsize=(5.6, 2.9))
ax.plot([p[0] for p in pts], [-p[1] for p in pts], "o-", c=C[0], label="eigenvalue test, $-\\sigma$ (leading)")
ax.plot([p[0] for p in pts if p[2]], [-p[2] for p in pts if p[2]], "s--", c=C[1], label="kick test, $-\\sigma$ (late decay)")
ax.axhline(0.577, c=C[2], ls=":", label="far-field bound at $A=0$: $V^2/4\\varepsilon$")
ax.set_yscale("log"); ax.set_xlabel("$A$"); ax.set_ylabel("decay rate $-\\sigma$"); ax.legend(frameon=False, fontsize=8)
ax.set_title("stab_A, $\\varepsilon=0.2$, $Le=1$: all stable, but the tests disagree in size", fontsize=9)
save(fig, "t6_results.png")
print("figures in", out)
