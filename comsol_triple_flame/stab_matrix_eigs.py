"""Independent eigenvalue solve from the matrices COMSOL assembled (case stab_mat).

COMSOL writes, for each stability point and variant (fixed = V held fixed, pinned = V free
with theta(pin) = 1/2):
    runs/<case>/<case>__stab_<step>_<value>__mat_<variant>_<K|D|Null|Nullf>.txt
as "row col value" triplets (0-based). With perturbations ~ e^{-lambda t} the reduced
problem is
    (Nullf^T K Null) x = lambda (Nullf^T D Null) x,     growth rate sigma = -Re(lambda).
Rows of D that are zero (algebraic equations, e.g. V - Vfix = 0) give infinite eigenvalues,
which shift-invert ignores.

What to look for:
  * "fixed": a translation eigenvalue |lambda| << 0.01 must be present. If it is here but
    not in COMSOL's __eig.txt, COMSOL's eigen study is the problem, not the model.
  * "pinned": the translation eigenvalue must be gone; the rest should match "fixed".

Usage:  python stab_matrix_eigs.py [runs] [n_eigs] [shift]
"""
import glob
import os
import re
import sys

import numpy as np

try:
    import scipy.sparse as sp
    import scipy.sparse.linalg as sla
except ImportError:
    sys.exit("scipy is needed: python -m pip install scipy")

NAME = re.compile(r"(?P<base>.+__stab_[^_]+_-?[0-9.]+)__mat_(?P<var>fixed|pinned)_K\.txt$")


def load(path):
    try:
        import pandas as pd
        d = pd.read_csv(path, sep=" ", comment="%", header=None).to_numpy()
    except ImportError:
        d = np.loadtxt(path, comments="%", ndmin=2)
    return d[:, 0].astype(np.int64), d[:, 1].astype(np.int64), d[:, 2].astype(float)


def matrices(prefix):
    trip = {m: load(f"{prefix}_{m}.txt") for m in ("K", "D", "Null", "Nullf")}
    lo = min(int(min(r.min(), c.min())) for r, c, _ in trip.values() if len(r))
    if lo != 0:
        print(f"    note: smallest index is {lo}, not 0; shifting indices down by {lo}")
        trip = {m: (r - lo, c - lo, x) for m, (r, c, x) in trip.items()}
    n = 1 + max(int(max(trip[m][0].max(), trip[m][1].max())) for m in ("K", "D"))
    n = max(n, 1 + int(trip["Null"][0].max()), 1 + int(trip["Nullf"][0].max()))
    m = 1 + max(int(trip["Null"][1].max()), int(trip["Nullf"][1].max()))
    K = sp.csr_matrix((trip["K"][2], (trip["K"][0], trip["K"][1])), shape=(n, n))
    D = sp.csr_matrix((trip["D"][2], (trip["D"][0], trip["D"][1])), shape=(n, n))
    N = sp.csr_matrix((trip["Null"][2], (trip["Null"][0], trip["Null"][1])), shape=(n, m))
    Nf = sp.csr_matrix((trip["Nullf"][2], (trip["Nullf"][0], trip["Nullf"][1])), shape=(n, m))
    return (Nf.T @ K @ N).tocsc(), (Nf.T @ D @ N).tocsc(), n, m


def eigs_near(Kc, Dc, k, shift):
    """Eigenvalues lambda of Kc x = lambda Dc x nearest the shift (shift-invert Arnoldi)."""
    lu = sla.splu((Kc - shift * Dc).tocsc())
    op = sla.LinearOperator(Kc.shape, matvec=lambda x: lu.solve(Dc @ x), dtype=float)
    mu, X = sla.eigs(op, k=k, which="LM", tol=1e-10, maxiter=20000)
    keep = np.abs(mu) > 1e-12                 # mu = 0 <-> infinite lambda (algebraic rows)
    lam = shift + 1.0 / mu[keep]
    X = X[:, keep]
    res = np.array([np.linalg.norm(Kc @ X[:, j] - lam[j] * (Dc @ X[:, j])) /
                    max(np.linalg.norm(Kc @ X[:, j]), 1e-300) for j in range(len(lam))])
    o = np.argsort(np.abs(lam))
    return lam[o], res[o]


def comsol_list(path, k=6):
    try:
        d = np.loadtxt(path, comments="%", ndmin=2)
    except (OSError, ValueError):
        return None
    lam = d[:, -5] + 1j * d[:, -4]
    return lam[np.argsort(np.abs(lam))][:k]


def fmt(l):
    return f"{-l.real:+.5f}" + ("" if abs(l.imag) < 1e-7 else f"±{abs(l.imag):.4f}i")


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    shift = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01
    files = sorted(glob.glob(os.path.join(runs, "*", "*__mat_*_K.txt")))
    if not files:
        print("no matrix files (…__mat_<variant>_K.txt) under", runs)
        return
    print(f"Eigenvalues from the assembled matrices, {k} nearest lambda = {shift}; "
          f"listed as sigma = -Re(lambda), nearest 0 first")
    for f in files:
        m = NAME.search(f)
        if not m:
            continue
        prefix = f[:-len("_K.txt")]
        base, var = m["base"], m["var"]
        print(f"\n  {os.path.basename(base)}  [{var}]")
        Kc, Dc, n, nr = matrices(prefix)
        n_alg = int(np.sum(np.abs(Dc).sum(axis=1).A.ravel() == 0))
        print(f"    {n} dofs, {nr} after constraints, {n_alg} algebraic rows (zero in D)")
        lam, res = eigs_near(Kc, Dc, k, shift)
        print("    python : " + "  ".join(fmt(l) for l in lam[:8]))
        print(f"    max relative residual {res.max():.1e}")
        c = comsol_list(os.path.join(os.path.dirname(f), os.path.basename(base) +
                                     ("__eig.txt" if var == "fixed" else "__eigpin.txt")))
        if c is not None:
            print("    COMSOL : " + "  ".join(fmt(l) for l in c))
        small = lam[np.abs(lam) < 1e-3]
        print("    -> translation eigenvalue (|lambda| < 1e-3): " +
              (f"present, lambda = {small[0].real:+.2e}{small[0].imag:+.2e}i" if len(small) else "absent")
              + ("   (expected: present)" if var == "fixed" else "   (expected: absent)"))
        lead = -lam.real
        print(f"    -> largest growth rate among these: sigma = {lead.max():+.5f}"
              + ("   UNSTABLE" if lead.max() > 1e-4 else ""))


if __name__ == "__main__":
    main()
