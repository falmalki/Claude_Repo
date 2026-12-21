# COMSOL model: triple flame against a Poiseuille flow in a porous‑wall channel

This is a COMSOL (5.4 – 6.3) implementation of the thermo‑diffusive model in
Al‑Malki & Daou, *Combust. Theory Model.* 17(6) (2013) 983–1002, eqs. (1)–(7).

| File | Purpose |
|---|---|
| `TripleFlamePoiseuille.java` | Full model through the COMSOL Java API: geometry, mesh, physics, eigenvalue V, three studies, plots and exported tables |
| `README.md` | How to run it, how to rebuild it in the GUI, and benchmark values |

## 1. Model as implemented

Unknowns are θ, y_F and y_O (fields) and the flame speed **V** (a global scalar, called `Vf` in COMSOL).

```
(V+u) θ_x  = ε ∇²θ        + ω/ε
(V+u) yF_x = (ε/LeF) ∇²yF − ω/ε
(V+u) yO_x = (ε/LeO) ∇²yO − ω/ε
u(y) = A [1 − ((1−S)/(1+S) + y/β)²]
ω    = β³/(4 LeF LeO) · yF · yO · exp(β(θ−1)/(1+α(θ−1)))
```

* **Domain:** x ∈ [−xL, xR], y ∈ [−2β/(1+S), 2βS/(1+S)], which is [−30, 60] × [−10, 10] for β = 10 and S = 1.
* **Inlet and both porous walls (Dirichlet):** θ = 0, y_F = 1+(1+S)y/2β, y_O = 1−(1+S)y/(2βS).
* **Outlet:** zero flux, i.e. ∂/∂x = 0.
* **Fixing V:** the speed is set by a pinning condition θ(0, y_pin) = θ_pin, with defaults y_pin = y* from eq. (12) and θ_pin = 0.5. One global equation does this in both kinds of study:

  ```
  tauV·dV/dt − (θ_p − θ_pin) − tauD·dθ_p/dt = 0
  ```

  * In the **time‑dependent** study it acts as a damped controller that moves the frame until the flame sits at the pinning point. With only the integral term it would oscillate without damping, so the `tauD` term is there to damp it.
  * In the **stationary** studies the time derivatives are zero, so it becomes the exact constraint, and Newton solves for V together with the fields.
* **Discretisation:** Coefficient Form PDE with quadratic Lagrange elements and the default streamline/crosswind stabilisation. The mesh has three levels: a fine zone around the leading edge (`hfine` = 0.04), the triple‑flame zone (`hmed` = 0.15) and coarse elsewhere.
* **Initial guess:** a Burke–Schumann (Le = 1) burnt state behind a parabolic front, x = cIC·(y−y_pin)². V starts from the asymptotic formula (17).

### Studies
1. **Time‑dependent start‑up** (t = 0…40) from that crude initial guess. You need to run it once per new parameter region.
2. **Stationary, continuation in A** (0 → 10), starting from Study 1. This gives V(A) for Fig. 3 and U(A) for Fig. 7.
3. **Stationary, continuation in ε** (0.2 → 3.8), starting from Study 1. This gives Figs. 4, 6 and 10. The sweep stops near extinction (ε_ext ≈ 3.7), and the code catches that.

For negative A, edit Study 2's list (e.g. `0 -0.5 -1 -2 -3 -4 -5`). A continuation must always start at the parameter value Study 1 was solved for.

## 2. Running it

```bash
comsolcompile TripleFlamePoiseuille.java          # creates TripleFlamePoiseuille.class
comsolbatch -inputfile TripleFlamePoiseuille.class
# Windows:  comsolcompile.exe ...  /  comsolbatch.exe -inputfile ...
```

This writes `triple_flame_poiseuille.mph` and `results_Time.txt`, `results_A.txt` (and `results_eps.txt` if Study 3 is on). You can then open the `.mph` in the GUI.

The switches `RUN_STUDY1/2/3` at the top of the class choose what is solved. If you set all of them to `false` you get an unsolved, ready‑to‑use `.mph`.

**Other ways to run it:**
* **Inside the GUI (6.x):** go to Developer › Model Methods, create a method and paste in the bodies of `build()`, `solve()` and `results()`. The `model` object is already available there.
* **LiveLink for MATLAB:** the syntax is the same. Drop the Java types and write `model.param.set(...)` and so on.

## 3. Building it by hand in the GUI (same in 5.4 and 6.3)

1. **Global › Parameters:** enter the parameters from `build()`: Ze, alph, Sst, LeF, LeO, eps, A, yFw, yOw, xL, xR, …, V_asym, V0, ypin, theta_pin, tauV, tauD.
2. **Geometry:**
   * Rectangle r1 for the channel, and inner rectangles r2 and r3 for mesh control.
   * A Point at (0, ypin).
   * Form Union.
3. **Definitions:**
   * Integration coupling `pin` on the pinning point.
   * Maximum coupling `maxop1` on all domains.
   * Variables `uP`, `yF0`, `yO0`, `om`, `thBS`, `Hic`, `thI`, `yFI`, `yOI`.
4. **Coefficient Form PDE** with dependent variables theta, yF, yO:
   * **c:** diagonal eps, eps/LeF, eps/LeO.
   * **β (convection):** (Vf+uP, 0) on each diagonal entry.
   * **f:** om/eps, −om/eps, −om/eps.
   * **d_a:** identity matrix.
   * **a, e_a, α, γ:** zero.
   * **Dirichlet:** on inlet + top wall + bottom wall, r = (0, yF0, yO0).
   * **Initial values:** thI, yFI, yOI.
5. **Global Equations** (in 6.x: Mathematics › ODE and DAE Interfaces):
   * Name `Vf`.
   * Equation `tauV*Vft-(pin(theta)-theta_pin)-tauD*pin(thetat)`.
   * Initial value `V0`.
6. **Mesh:** Free Triangular, with Size nodes hmed on r2 and hfine on r3. Add the r3 node last so it takes precedence.
7. **Studies:**
   * Time Dependent, range(0,1,40).
   * Stationary, with Values of dependent variables › Initial values = Solution of Study 1 (last time), and an Auxiliary sweep on A or eps with *Run continuation for* set to that parameter.

## 4. Benchmark values from the paper (β = 10, α = 0.85, S = 1, Le = 1)

| Case | Paper value |
|---|---|
| ε = 0.2, A = −5 | V = 5.66 (Fig. 5) |
| ε = 0.2, A = 0 | V ≈ +0.67 (Fig. 10). Fig. 5 prints "−0.67", which is a sign typo: Fig. 10 and Fig. 6 (U = V+A ≈ 0.7) both give a positive value. |
| ε = 0.2, A = 3 | V = −2.29 |
| ε = 0.2, A = 5 | V = −4.24 |
| ε = 0.2, A = 10 | V = −8.95, with premixed wings concave towards the fresh gas |
| Extinction | ε_ext ≈ 3.7, independent of A (Figs. 6, 10) |
| ε ≲ 0.5 | U = V + A ≈ the same for all |A| < 5 (Fig. 6) |
| Finite‑β offset | Numerical V lies slightly below eq. (17). Rescaling by the computed planar speed S_L⁰ removes the gap (Fig. 3). |

For S = 2 (Figs. 11–14), set `Sst = 2`. Then `ystar` = 4/9 and the pinning point moves to it automatically. The domain becomes y ∈ [−6.67, 13.33].

## 5. Practical notes

* **Grid independence:**
  * At ε = 0.2 the reaction zone is about ε/β = 0.02 thick. `hfine` = 0.04 with quadratic elements is adequate, but for the ε = 0.1 cases use `hfine` = 0.02, or add Adaptive Mesh Refinement on Study 2/3 with error indicator `om`.
  * The default mesh gives about 10⁵ triangles, roughly 6·10⁵ DOFs, which is close to the 200,000 grid points the paper reports.
* **Large A (≥ 5):**
  * The leading edge may move off y = 0. It can even disappear for S = 2, A > A_c ≈ 4.37, where flame tips form.
  * The pinning point stays where it is, so the flame simply settles elsewhere. If Newton fails, use smaller A steps or rerun Study 1 at the new A.
* **Extinction fronts (U < 0):** use θ_pin = 0.5 for these too. The edge then sits downstream of the pinning point, as in the right‑hand panels of Fig. 9.
* **Mesh during sweeps:** an auxiliary sweep keeps the mesh fixed. Build it for the smallest ε in the sweep.
* **Units:** the model is dimensionless. Unit warnings (orange expressions) are harmless. To silence them, set *Root › Unit system = None*.

## 6. First run: COMSOL 5.4, default settings (β = 10, α = 0.85, S = 1, Le = 1, ε = 0.2)

889k DOFs. Study 1 took 11 min. The whole run (Studies 1 and 2) took 90 min.

| A | V (this model) | V (paper, Fig. 5) | U = V + A (this model) | U (paper, Figs. 6/7, read off) |
|---|---|---|---|---|
| 0  | 0.679  | ≈ 0.67 | 0.679 | ≈ 0.68 |
| 3  | −2.265 | −2.29  | 0.735 | ≈ 0.72 |
| 5  | −4.176 | −4.24  | 0.824 | ≈ 0.78–0.80 |
| 10 | −8.826 | −8.95  | 1.174 | ≈ 1.2 (Fig. 6) |

* max ω = 1.007 for every A. The paper reports ω_max = 1.00 at β = 10, A = 10 (Fig. 8).
* In Study 1, θ at the pinning point converged to 0.5000 and V to 0.67944 by t = 40. There was one small overshoot near t = 4, and then it settled.
* The paper's values do not quite agree with each other. Its Fig. 5 V values give U = 1.05 at A = 10, while Fig. 6 shows about 1.2. This run lies between them, closer to Fig. 6.

## 7. Figures

After each run, copy its `results_*.txt` into a new folder `results/<run name>/` and run:

```bash
python make_figures.py results/<run name>
```

The PNGs go to `figures/<run name>/`. The script draws whatever the folder contains:

| Results file | Figures |
|---|---|
| `results_Time.txt` | Start-up history |
| `results_A.txt` | V, V − V_asym and U against A, with the paper's Fig. 5 values for comparison |
| `results_eps.txt` | V and U against ε |
| `fields_A.txt`, `fields_eps.txt` | Fig. 5–style maps of ω/ω_max and θ on the window x ∈ [−5, 10], y ∈ [−4, 4] (grid exports) |

## 8. Run 2 settings (mesh check + field maps)

* Leading-edge zone refined from `hfine` = 0.04 to 0.02 and shrunk to x ∈ [−1.5, 3], |y − y_pin| ≤ 2, to keep the run within 16 GB of RAM. Expect about 1.2–1.5M DOFs.
* Study 1 shortened to t = 0…20. Run 1 had converged by t ≈ 10.
* A grid export of ω/ω_max and θ for A = 0, 3, 5, 10 is written to `fields_A.txt`, about 10 MB. If COMSOL 5.4 rejects the selection of A values, all 13 are exported instead, about 30 MB.

## 9. Reproducing every figure of the paper

Files:

| File | Role |
|---|---|
| `TripleFlamePaper.java` | One model, 19 *cases*. Each case does a start-up and then a chain of continuation sweeps. |
| `run_paper.ps1` | Runs cases with COMSOL, one folder per case. It skips finished cases, so it can be restarted. |
| `make_paper_figures.py` | Draws Figs 3–14 from whatever cases are finished. Figs 13–14 are analytical. It also computes the planar flame speed S_L⁰ needed for Fig. 3. |

### Running (Windows, COMSOL 5.4)

From the folder containing these files, in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass       # allow the script in this window
.\run_paper.ps1 -List                           # cases, figures, rough run times
.\run_paper.ps1 -Group core                     # Figs 3, 4, 5 and part of 6, 7, 9, 10 (~14 h)
.\run_paper.ps1 -Group all                      # everything (~1.5-2.5 days)
.\run_paper.ps1 -Cases S2,beta15                # any selection
```

* Progress of the case currently running: `Get-Content .\runs\<case>\run.log -Tail 40 -Wait`.
* For a COMSOL version other than 5.4, add `-ComsolBin "C:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64"`.

### Figures

```powershell
pip install numpy scipy matplotlib
python make_paper_figures.py runs paper_figures
```

Or zip `runs\` without the `.class` files and send it, and the figures are produced from it.

| Paper figure | Cases needed |
|---|---|
| 3 (V vs A, ε = 0.1, rescaled) | A_eps0.1 |
| 4 (V vs ε, A = 1, 0, −1) | eps_A1, eps_A0, eps_A-1 |
| 5 (ω, θ fields, ε = 0.2) | A_eps0.2 |
| 6, 10 (U, V vs ε) | eps_A10, eps_A5, eps_A1, eps_A0, eps_A-1, eps_A-5 |
| 7 (U vs A) | A_eps0.1, A_eps0.2, A_eps0.5, A_eps1, A_eps2, A_eps3, A_eps3.6 |
| 8 (β = 10–25, A = 10) | A_eps0.2, beta15, beta20, beta25 |
| 9 (ω grid in ε and A) | the six eps_A* cases |
| 11 (S = 2) | S2 |
| 12 (S = 2, β = 10–30) | S2, S2_beta20, S2_beta30 |
| 13, 14 (analytical, S = 2) | none. Already in `paper_figures/`. The turning point comes out at (4.371, −0.509); the paper gives (4.37, −0.510). |

### Notes

* **Planar flame speed:** S_L⁰ = 0.7926 at β = 10, α = 0.85. Run 1 then gives V/S_L⁰ = 0.857 at A = 0, ε = 0.2, against the asymptotic value of 0.859. That is the rescaling of Fig. 3.
* **Resolution at ε = 0.1:** the reaction zone there is ε/β = 0.01 thick, which the default mesh (`hfine` = 0.02) resolves only marginally. Check V at ε = 0.1 with `hfine` = 0.01 if it matters.
* **Large result files:** no `.mph` is kept (`-nosave`, `SAVE_MPH = false`). With 1.3M DOFs and up to 45 stored solutions per case, each one would be about 1 GB. Set `SAVE_MPH = true` in the Java file to keep them.
* **Expected stops:** sweeps that reach extinction (ε ≈ 3.7) or loss of the leading edge (S = 2, A > 4.37) stop there by design. Every value converged before the stop is still written.

## 10. Stability of the steady triple flames (extension)

The paper only computes steady solutions. The `stab_*` cases test whether those solutions are stable, with two independent tests at each selected point of a branch.

**(a) Linear stability (COMSOL Eigenvalue study).**
- **Setup:** the equations are linearised about the converged steady solution, and the flame speed V is held at its steady value. The switch `eigm = 1` turns the V-equation into δV = 0.
- **Output:** the `NEIGS` = 12 eigenvalues λ closest to `EIG_SHIFT` = 0.
- **Sign convention:** COMSOL writes perturbations as e^(−λt), so the growth rate is σ = −Re λ, and σ > 0 means unstable. The perturbation test below checks this sign.
- **Translation mode:** one eigenvalue sits at about 0. This is the neutral sideways shift of the flame, present because V is fixed, and it is excluded from the verdict. If it is missing, the linearisation point was not the steady flame, and the summary flags this.

**(b) Nonlinear check (time-dependent kick).**
- **Setup:** starting from the steady solution, a hot-spot heat pulse (`pertAmp`, radius `pertR`, centred one unit ahead of the leading edge, held on for 0 < t < 1 in a first time-dependent study) kicks the flame. A second study, started from the end of the first with the hot spot off, lets it evolve freely until t = 30, with the V controller active.
- **Measurement:** the growth or decay rate of the response is fitted to the envelope of V(t) − V_steady.

| Case | Branch | Test points |
|---|---|---|
| `stab_A` | S = 1, ε = 0.2 | A = −5, 0, 5, 10 |
| `stab_eps` | S = 1, A = 0 | ε = 0.2, 1, 2, 3, 3.5, 3.7 (towards extinction) |
| `stab_S2` | S = 2, ε = 0.2 | A = −5, 0, 3, 5 |
| `stab_Le2_eps` | Le_F = Le_O = 2 (exploratory) | ε = 0.2 … 3 |

Diagnostic cases (`-Group diag`):

| case | what it tests |
|---|---|
| `stab_diag` | A = 0 and 10, coarse mesh. The eigenvalue problem is solved three ways: about the steady solution with V fixed (`__eig.txt`), about the start-up guess (`__eiginit.txt`), and with V free and the flame pinned (`__eigpin.txt`). The kick test runs with V held at its steady value, so the flame is free to drift. If the first two spectra are identical, COMSOL is not linearising about the steady solution. A drift that persists after the kick shows the neutral translation mode that the eigen solve should find. |
| `stab_domR_A10` | Eigenvalues only, A = 10, outlet moved to x_R = 120. This checks whether the slow modes are fed from the outlet. |

| `stab_mat` | A = 0 and 10, coarse mesh. COMSOL assembles the Jacobian K and the mass matrix D at the steady flame and writes them to `__mat_*.txt`. `stab_matrix_eigs.py` then solves the eigenvalue problem in Python (needs scipy), independently of COMSOL's eigenvalue solver. |

`make_stability_figures.py` prints a "Linearisation diagnosis" block for these runs.

The Le = 1 cases are expected to be stable, so they serve as the check of the method. `stab_Le2_eps` explores whether a Lewis number above 1 destabilises the flame near extinction. Edge flames with Le > 1 are known to oscillate under some conditions, but nothing is assumed here.

Run and analyse:

```powershell
.\run_paper.ps1 -Group stab              # or -Cases stab_eps
python make_stability_figures.py runs stability_figures
```

Outputs per case:
- `stability_summary.csv`: σ_lead and σ_pert, a verdict from each test, and whether they agree.
- `<case>_spectra.png`: eigenvalues in the (σ, frequency) plane.
- `<case>_growth_rate.png`: σ along the branch from both tests.
- `<case>_perturbation.png`: V(t) and ω_max(t) after the kick.
- `<case>_modes.png`: the leading mode shape.

Notes:
* **Memory:** the eigenvalue solve factorises a complex matrix of the same size as the steady problem, about twice the memory of a stationary step. If 16 GB is not enough, set `hfine` to 0.03 or `NEIGS` to 6.
* **Limitation:** perturbations are two-dimensional and confined to the channel. Three-dimensional modes are not captured.
* **Untested parts:** `make_stability_figures.py` was checked on synthetic data with known growth rates, including an oscillatory instability, and recovers them to three digits. The COMSOL side has not yet run in COMSOL 5.4.

### Replay of the kick test

Every kick test also writes `__kick_on.txt` and `__kick_off.txt`: θ and ω on a 0.4 grid over the whole channel width (x from −10 to 30), at every output time. `make_kick_replay.py runs kick_replay` turns them into:
- a GIF per point: the disturbance θ − θ_steady, with colours scaled to each frame, over the steady reaction zone, plus its size on a log scale;
- a compact JSON per point for the status page's replay panel;
- `kick_summary.csv` with three numbers per point:
  - the peak size of the disturbance and when it occurs;
  - its *transient amplification*, meaning how much it grows after the hot spot is switched off before it decays;
  - its late decay rate.


### Live status page (automatic)

`run_paper.ps1` calls `publish_live.ps1` every 30 minutes while a `stab*` case runs and once
after it ends. That script runs the three analysis scripts on `runs\`, keeps only the small
outputs (figures, tables, replay JSON, `stab_status.json`), and pushes them to
`comsol_triple_flame/live/` on this branch from a separate clone (`$HOME\Claude_Repo_live`).
A scheduled job in the Claude session copies changed files onto the status page every few
hours. Needs Git for Windows; the first push asks you to sign in to GitHub in the browser.
`-NoPublish` turns it off; `.\publish_live.ps1` pushes once by hand.
