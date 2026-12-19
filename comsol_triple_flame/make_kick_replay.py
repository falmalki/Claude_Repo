"""
make_kick_replay.py - replay of the hot-spot kick test: how the disturbance grows,
moves and dies out (or does not).

    python make_kick_replay.py [runs_dir] [out_dir]      (defaults: runs, kick_replay)

Reads, for every stability point, the field files written by TripleFlamePaper.java
    <CASE>__stab_<step>_<value>__kick_on.txt    hot spot on,  0 <= t <= 1
    <CASE>__stab_<step>_<value>__kick_off.txt   free evolution, 1 <= t <= T
(theta and omega on a grid over the channel, every output time) and writes
    kick_<CASE>_<step>_<value>.gif    animation: disturbance theta - theta_steady, with the
                                      steady reaction zone outlined, and the disturbance size
                                      against time on a log scale
    kick_<CASE>_<step>_<value>.json   the same data, compact, for the status page's replay panel
    kick_summary.csv                  per point: peak size, transient amplification after the
                                      kick, late decay rate sigma

The steady state is the first frame (t = 0): the kick test starts from the steady flame.
"""
import base64
import csv
import glob
import json
import os
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})
NAME = re.compile(r"(?P<case>.+?)__stab_(?P<step>[^_]+)_(?P<val>-?[0-9.]+)__kick_(?P<part>on|off)\.txt$")
COL = re.compile(r"\b(theta|om)\b[^@%]*?@\s*t\s*=\s*([-+0-9.eE]+)")
PAR = {"Ap": "A", "Am": "A", "Eu": "eps", "Ed": "eps", "E": "eps", "A": "A"}


def read_export(path):
    """COMSOL grid Data export -> x, y (1-D), times, {var: array[time, ny, nx]}."""
    header, rows = "", []
    for ln in open(path):
        if ln.lstrip().startswith("%"):
            if "@" in ln:
                header = ln
        elif ln.strip():
            rows.append([float(v) if v.lower() != "nan" else np.nan for v in ln.split()])
    d = np.array(rows)
    cols = COL.findall(header)
    if not cols:
        raise ValueError(f"{path}: no 'theta @ t=' columns in the header")
    x, y = np.unique(d[:, 0]), np.unique(d[:, 1])
    ix, iy = np.searchsorted(x, d[:, 0]), np.searchsorted(y, d[:, 1])
    times = sorted({float(t) for _, t in cols})
    out = {v: np.full((len(times), len(y), len(x)), np.nan) for v in ("theta", "om")}
    for j, (var, t) in enumerate(cols):
        out[var][times.index(float(t)), iy, ix] = d[:, 2 + j]
    return x, y, np.array(times), out


def load_point(f_on, f_off):
    x, y, t1, a = read_export(f_on)
    if f_off and os.path.exists(f_off):
        _, _, t2, b = read_export(f_off)
        keep = t2 > t1[-1] + 1e-9
        t = np.concatenate([t1, t2[keep]])
        f = {v: np.concatenate([a[v], b[v][keep]]) for v in a}
    else:
        t, f = t1, a
    return x, y, t, f


def tip_x(th, x):
    """Leading-edge position: smallest x, over all rows y, where theta first reaches 0.5
    (not used for the alignment, which fits the shift of the whole flame instead)."""
    best = np.inf
    for row in th:
        r = np.nan_to_num(row)
        i = np.argmax(r >= 0.5)
        if r[i] >= 0.5 and i > 0:
            best = min(best, x[i - 1] + (0.5 - r[i - 1]) / (r[i] - r[i - 1]) * (x[i] - x[i - 1]))
    return best


def analyse(x, y, t, f):
    """Disturbance of the flame's SHAPE: the steady flame is first moved to where the
    kicked flame's tip is now, so a mere shift of the whole flame does not count."""
    th0, om0 = f["theta"][0], f["om"][0]
    T0 = np.nan_to_num(th0)

    def moved(d):                         # steady flame moved downstream by d
        return np.array([np.interp(x - d, x, r) for r in T0])

    def misfit(th, d):
        return np.nansum((th - moved(d)) ** 2)

    shift = []
    for th in f["theta"]:                 # best-fitting shift: coarse scan, then refine
        th = np.nan_to_num(th)
        ds = np.arange(-3, 3.001, 0.1)
        d = ds[int(np.argmin([misfit(th, v) for v in ds]))]
        for h in (0.02, 0.004):
            ds = d + np.arange(-5, 6) * h
            d = ds[int(np.argmin([misfit(th, v) for v in ds]))]
        shift.append(d)
    shift = np.array(shift)
    base = np.array([moved(d) for d in shift])
    dth = f["theta"] - base
    full = f["theta"] - th0[None]
    dA = (x[1] - x[0]) * (y[1] - y[0])
    norm = np.sqrt(np.nansum(dth ** 2, axis=(1, 2)) * dA)
    norm_full = np.sqrt(np.nansum(full ** 2, axis=(1, 2)) * dA)
    ommax = np.nanmax(f["om"], axis=(1, 2))
    i_end = int(np.searchsorted(t, 1.0 + 1e-9)) - 1          # end of the kick
    after = t >= 1.0 - 1e-9
    peak_i = int(np.nanargmax(np.where(after, norm, -np.inf)))
    amp = norm[peak_i] / norm[i_end] if norm[i_end] > 0 else np.nan
    # late decay: straight-line fit of log(norm) over the last half of the free evolution
    late = t >= t[after][0] + 0.5 * (t[-1] - t[after][0])
    ok = late & (norm > 0)
    sigma = np.polyfit(t[ok], np.log(norm[ok]), 1)[0] if ok.sum() >= 4 else np.nan
    return dth, om0, norm, ommax, shift, norm_full, {"t_kick_end": float(t[i_end]), "norm_kick_end": float(norm[i_end]),
                                   "t_peak": float(t[peak_i]), "norm_peak": float(norm[peak_i]),
                                   "amplification": float(amp), "sigma_late": float(sigma),
                                   "norm_final": float(norm[-1]),
                                   "max_shift": float(shift[np.argmax(np.abs(shift))])}


def to_json(path, meta, x, y, t, dth, om0, norm, ommax, shift, norm_full):
    """Frames as int8 (each frame scaled to its own maximum, scale stored), steady omega as uint8."""
    frames, scale = [], []
    for k in range(len(t)):
        F = np.nan_to_num(dth[k])
        m = float(np.max(np.abs(F)))
        scale.append(m)
        q = np.zeros_like(F, dtype=np.int8) if m == 0 else np.round(F / m * 127).astype(np.int8)
        frames.append(base64.b64encode(q.tobytes()).decode())
    om = np.nan_to_num(om0)
    omq = np.round(255 * om / max(om.max(), 1e-30)).astype(np.uint8)
    json.dump({**meta, "nx": len(x), "ny": len(y), "x0": float(x[0]), "dx": float(x[1] - x[0]),
               "y0": float(y[0]), "dy": float(y[1] - y[0]), "t": [round(float(v), 4) for v in t],
               "scale": scale, "frames": frames, "steady_om": base64.b64encode(omq.tobytes()).decode(),
               "norm": [float(v) for v in norm], "ommax": [float(v) for v in ommax],
               "shift": [float(v) for v in shift], "norm_full": [float(v) for v in norm_full]},
              open(path, "w"))


def to_gif(path, title, x, y, t, dth, om0, norm, shift, fps=8):
    # colours scaled to each frame's own maximum: the shape stays visible while the
    # disturbance shrinks, and the slowest mode emerges at late times. Size: lower panel.
    fig = plt.figure(figsize=(7.6, 5.4))
    ax = fig.add_axes([0.08, 0.40, 0.86, 0.52])
    tr = fig.add_axes([0.08, 0.08, 0.86, 0.22])
    im = ax.imshow(dth[0], origin="lower", extent=[x[0], x[-1], y[0], y[-1]], cmap="RdBu_r",
                   vmin=-1, vmax=1, aspect="auto", interpolation="bilinear")
    om = np.nan_to_num(om0)
    ax.contour(x, y, om / max(om.max(), 1e-30), levels=[0.1, 0.5], colors=[INK2, INK], linewidths=0.8)
    ax.set(xlabel="x", ylabel="y")
    head = ax.set_title("", loc="left", fontsize=10)
    pos = norm[norm > 0]
    tr.semilogy(t[norm > 0], pos, color="#257de0", lw=1.4)
    tr.set_ylim(pos.min() / 2, pos.max() * 2)
    tr.axvspan(0, 1, color=GRID, lw=0)
    cur = tr.axvline(t[0], color="#f47230", lw=1.2)
    tr.set(xlabel="t", ylabel="shape change")
    tr2 = tr.twinx()
    tr2.plot(t, shift, color="#f2a600", lw=1.2)
    tr2.set_ylabel("flame shift", color="#9a6a00")
    tr2.spines["right"].set_visible(True)
    tr.grid(True, color=GRID, lw=0.8)

    def draw(k):
        m = np.nanmax(np.abs(dth[k]))
        im.set_data(dth[k] / m if m > 0 else dth[k])
        cur.set_xdata([t[k], t[k]])
        head.set_text(f"{title}   t = {t[k]:.2f}" + ("   (hot spot on)" if t[k] < 1 - 1e-9 else "")
                      + f"   flame shift {shift[k]:+.2f}"
                      + "\nchange of shape (steady flame moved to the current tip), colours scaled"
                      " to this frame; outline: steady reaction zone")
        return im, cur, head

    animation.FuncAnimation(fig, draw, frames=len(t), blit=False).save(
        path, writer=animation.PillowWriter(fps=fps))
    plt.close(fig)


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    out = sys.argv[2] if len(sys.argv) > 2 else "kick_replay"
    os.makedirs(out, exist_ok=True)
    found = {}
    for p in glob.glob(os.path.join(runs, "*", "*__kick_*.txt")):
        m = NAME.search(os.path.basename(p))
        if m:
            found.setdefault((m["case"], m["step"], m["val"]), {})[m["part"]] = p
    if not found:
        print("no kick field files (__kick_on.txt) under", runs)
        return
    summary = []
    for (case, step, val), parts in sorted(found.items()):
        if "on" not in parts:
            continue
        tag = f"{case}_{step}_{val}"
        x, y, t, f = load_point(parts["on"], parts.get("off"))
        dth, om0, norm, ommax, shift, norm_full, s = analyse(x, y, t, f)
        par = PAR.get(step, "?")
        meta = {"case": case, "step": step, "par": par, "value": float(val), **s}
        to_json(os.path.join(out, f"kick_{tag}.json"), meta, x, y, t, dth, om0, norm, ommax, shift, norm_full)
        to_gif(os.path.join(out, f"kick_{tag}.gif"), f"{case}, {par} = {val}", x, y, t, dth, om0, norm, shift)
        summary.append({"case": case, "point": f"{par}={val}", **{k: f"{v:.4g}" for k, v in s.items()}})
        print(f"{case:14s} {par}={val:6s}  peak {s['norm_peak']:.3g} at t={s['t_peak']:.1f}  "
              f"amplification after kick {s['amplification']:.2f}  late sigma {s['sigma_late']:+.4f}  "
              f"largest flame shift {s['max_shift']:+.2f}")
    with open(os.path.join(out, "kick_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0]))
        w.writeheader(); w.writerows(summary)
    print("wrote", out)


if __name__ == "__main__":
    main()
