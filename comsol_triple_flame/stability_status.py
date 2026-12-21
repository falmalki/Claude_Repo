"""
stability_status.py - progress and results of the stab_* cases, as JSON for the
live status page.

    python stability_status.py [runs_dir] [fig_dir] [json_out] [kick_dir] [page_prefix]
        defaults: runs  stability_figures  stab_status.json  (none)  (none)

The status-page builder (build_status_page.py on the simulation PC) can either
run this script and read stab_status.json, or import it:

    from stability_status import stab_status
    D["stab"] = stab_status("runs", "figs")   # figures go next to the page's other figures

The page's Stability section reads D["stab"] (see the STABILITY block in
index.html); when it is missing the section shows "waiting".
"""
import json
import os
import sys
import time

import numpy as np

from make_stability_figures import analyse, PAR

# Planned test points, as in TripleFlamePaper.java (Step.stab).
EIG_ONLY = {"stab_check", "stab_dom_A10", "stab_domR_A10", "stab_mat"}

PLAN = {
    "stab_smoke": {"what": "check: coarse mesh, A = 1, every feature once (~3 min)", "par": "A",
                   "values": [1]},
    "stab_check": {"what": "check: eigenvalues only, A = 0 and 10, search from 0.05", "par": "A",
                   "values": [0, 10]},
    "stab_dom_A10": {"what": "check: eigenvalues only, A = 10, upstream length 60", "par": "A",
                     "values": [10]},
    "stab_diag": {"what": "diagnosis: A = 0 and 10 linearised 3 ways (steady, start-up, pinned) + kick with V fixed",
                  "par": "A", "values": [0, 10]},
    "stab_mat": {"what": "check: K and D matrices exported at A = 0 and 10, eigenvalues solved in Python",
                 "par": "A", "values": [0, 10]},
    "stab_domR_A10": {"what": "check: eigenvalues only, A = 10, downstream length 120", "par": "A",
                      "values": [10]},
    "stab_A": {"what": "S = 1, eps = 0.2, Le = 1: A = -5, 0, 5, 10", "par": "A",
               "values": [-5, 0, 5, 10]},
    "stab_eps": {"what": "S = 1, A = 0, Le = 1: eps = 0.2 ... 3.7 (towards extinction)", "par": "eps",
                 "values": [0.2, 1, 2, 3, 3.5, 3.7]},
    "stab_S2": {"what": "S = 2, eps = 0.2, Le = 1: A = -5, 0, 3, 5", "par": "A",
                "values": [-5, 0, 3, 5]},
    "stab_Le2_eps": {"what": "Le = 2 (beyond the paper), A = 0: eps = 0.2 ... 3", "par": "eps",
                     "values": [0.2, 0.6, 1, 1.4, 1.8, 2.2, 2.6, 3]},
}
STALE_H = 3.0   # a case whose run.log has not changed for this long is reported as stopped


def _num(v):
    return None if v is None or not np.isfinite(v) else float(v)


def case_status(runs, case, n_done, n_total):
    d = os.path.join(runs, case)
    if os.path.exists(os.path.join(d, f"{case}__DONE.txt")) or n_done >= n_total:
        return "done"
    log = os.path.join(d, "run.log")
    if not os.path.isdir(d) or not os.path.exists(log):
        return "waiting"
    age_h = (time.time() - os.path.getmtime(log)) / 3600
    return "running" if age_h < STALE_H else "stopped"


def log_tail(path, n=12000):
    """Last progress line of a COMSOL batch log (what it is doing right now)."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2); size = fh.tell(); fh.seek(max(0, size - n))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    keep = [ln.strip(" -\t") for ln in lines
            if "Current Progress" in ln or ln.startswith("---") or "Parameter" in ln or "Time" in ln]
    return keep[-1][:160] if keep else ""


def stab_status(runs="runs", fig_dir="stability_figures", fig_prefix=None,
                kick_dir=None, kick_prefix=None):
    """Dictionary for the page. fig_prefix / kick_prefix: paths of fig_dir / kick_dir as
    seen from the page (default: the directories themselves)."""
    fig_prefix = fig_dir if fig_prefix is None else fig_prefix
    pts, _ = analyse(runs, fig_dir, quiet=True)

    points = []
    for (case, step, val) in sorted(pts):
        r = pts[(case, step, val)]
        e, q = r.get("E"), r.get("P")
        se = _num(e["sigma_lead"]) if e else None
        sp = _num(q["sigma_pert"]) if q else None
        points.append({
            "case": case, "par": PAR.get(step, "?"), "value": val,
            "sigma_eig": se, "freq": _num(e["omega_lead"]) if e else None,
            "n_growing": e["n_growing"] if e else None,
            "translation": None if not e else e["translation"] is not None,
            "sign_suspect": bool(e["sign_suspect"]) if e else False,
            "sigma_pert": sp, "oscillatory": bool(q["oscillatory"]) if q else None,
            "kick": _num(q["kick"]) if q else None,
            # pert file only: the eigen step ran but the kick has not finished, or vice versa
            # eigenvalue-only check cases (no kick test) are complete once the eigenvalues exist
            "complete": e is not None and (q is not None or case in EIG_ONLY),
        })

    cases = []
    for case, p in PLAN.items():
        mine = [x for x in points if x["case"] == case]
        n = sum(1 for x in mine if x["complete"])
        st = case_status(runs, case, n, len(p["values"]))
        info = f"{n} of {len(p['values'])} points"
        if st == "stopped":
            info += f"; run.log unchanged for over {STALE_H:g} h"
        if st == "running":
            now = log_tail(os.path.join(runs, case, "run.log"))
            if now:
                info += f"; now: {now}"
        cases.append({"case": case, "what": p["what"], "status": st, "done_pts": n,
                      "total_pts": len(p["values"]), "info": info})

    figs = []
    for case in PLAN:
        for kind, cap in [("growth_rate", "growth rate along the branch, both tests"),
                          ("perturbation", "response to the hot-spot kick"),
                          ("spectra", "eigenvalues nearest 0"),
                          ("modes", "leading mode shape")]:
            f = f"{case}_{kind}.png"
            if os.path.exists(os.path.join(fig_dir, f)):
                figs.append({"file": f"{fig_prefix}/{f}", "cap": f"{case}: {cap}", "case": case})

    kicks = []
    if kick_dir and os.path.isdir(kick_dir):
        kp = kick_dir if kick_prefix is None else kick_prefix
        for f in sorted(os.listdir(kick_dir)):
            if f.startswith("kick_") and f.endswith(".json"):
                try:
                    m = json.load(open(os.path.join(kick_dir, f)))
                    lab = f"{m['case']}, {m['par']} = {m['value']:g}"
                except Exception:
                    lab = f[5:-5]
                kicks.append({"file": f"{kp}/{f}", "label": lab})

    return {"updated": time.strftime("%a %d %b, %H:%M"), "cases": cases,
            "points": points, "figs": figs, "kicks": kicks}


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    figs = sys.argv[2] if len(sys.argv) > 2 else "stability_figures"
    out = sys.argv[3] if len(sys.argv) > 3 else "stab_status.json"
    kicks = sys.argv[4] if len(sys.argv) > 4 else None
    pre = sys.argv[5] if len(sys.argv) > 5 else None        # path prefix as seen from the page
    s = stab_status(runs, figs, pre, kicks, pre)
    with open(out, "w") as fh:
        json.dump(s, fh, indent=1)
    for c in s["cases"]:
        print(f"{c['case']:14s} {c['status']:8s} {c['info']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
