<#
  run_paper.ps1 - runs the COMSOL cases that reproduce Al-Malki & Daou (2013).

  Examples (from the folder holding this script and TripleFlamePaper.java):
    .\run_paper.ps1 -List                       # show cases and what they give
    .\run_paper.ps1 -Cases A_eps0.2             # one case
    .\run_paper.ps1 -Cases A_eps0.2,S2          # several cases
    .\run_paper.ps1 -Group core                 # a predefined group
    .\run_paper.ps1 -Group all                  # every paper figure (1.5-2.5 days)
    .\run_paper.ps1 -Group stab                 # stability tests (extension, ~1 day)

  Finished cases (those with <case>__DONE.txt) are skipped, so the script can be
  stopped and restarted. Use -Force to recompute a finished case.
  Results go to  <RunRoot>\<case>\  (default: .\runs\<case>\).
  While stability cases run, publish_live.ps1 sends the results to GitHub every
  $PublishMinutes minutes and after each case, so the status page updates by itself
  (needs Git for Windows; -NoPublish turns this off).
#>
param(
  [string[]]$Cases,
  [ValidateSet("core", "fig7", "eps", "beta", "S2", "stab", "check", "diag", "all")][string]$Group,
  [string]$ComsolBin = "C:\Program Files\COMSOL\COMSOL54\Multiphysics\bin\win64",
  [string]$RunRoot = (Join-Path $PSScriptRoot "runs"),
  [switch]$List,
  [switch]$Force,
  [switch]$NoPublish,
  [int]$PublishMinutes = 30
)

$catalog = [ordered]@{
  "A_eps0.2"  = "A = -5..10, eps = 0.2       -> Figs 3, 5, 7, 8 (beta = 10)  ~2 h"
  "A_eps0.1"  = "A = -5..5,  eps = 0.1       -> Figs 3, 7                     ~2 h"
  "eps_A0"    = "eps = 0.1..3.8, A = 0       -> Figs 4, 6, 9, 10              ~4 h"
  "eps_A1"    = "eps = 0.1..3.8, A = 1       -> Figs 4, 6, 9, 10              ~4 h"
  "eps_A-1"   = "eps = 0.1..3.8, A = -1      -> Figs 4, 6, 9, 10              ~4 h"
  "eps_A5"    = "eps = 0.1..3.8, A = 5       -> Figs 6, 9, 10                 ~4 h"
  "eps_A10"   = "eps = 0.1..3.8, A = 10      -> Figs 6, 9, 10                 ~5 h"
  "eps_A-5"   = "eps = 0.1..3.8, A = -5      -> Figs 6, 9, 10                 ~4 h"
  "A_eps0.5"  = "A = -5..5, eps = 0.5        -> Fig 7                         ~1.5 h"
  "A_eps1"    = "A = -5..5, eps = 1          -> Fig 7                         ~1.5 h"
  "A_eps2"    = "A = -5..5, eps = 2          -> Fig 7                         ~2 h"
  "A_eps3"    = "A = -5..5, eps = 3          -> Fig 7                         ~2.5 h"
  "A_eps3.6"  = "A = -5..5, eps = 3.6        -> Fig 7                         ~3 h"
  "beta15"    = "beta = 15, A = 0..10        -> Fig 8                         ~2 h"
  "beta20"    = "beta = 20, A = 0..10        -> Fig 8                         ~2 h"
  "beta25"    = "beta = 25, A = 0..10        -> Fig 8                         ~2.5 h"
  "S2"        = "S = 2, A = -10..10          -> Fig 11                        ~3 h"
  "S2_beta20" = "S = 2, beta = 20, A = +-5   -> Fig 12                        ~2 h"
  "S2_beta30" = "S = 2, beta = 30, A = +-5   -> Fig 12                        ~2.5 h"
  "stab_smoke"   = "STABILITY smoke test: coarse mesh, A = 1, all features ~10 min"
  "stab_check"   = "STABILITY eigenvalues only, A = 0 and 10, shift 0.05      ~1 h"
  "stab_dom_A10" = "STABILITY eigenvalues only, A = 10, xL = 60 (domain test) ~1 h"
  "stab_diag"    = "STABILITY diagnosis: A = 0, 10 eigen 3 ways + V-fixed kick ~1.5 h"
  "stab_mat"     = "STABILITY matrices K, D at A = 0, 10 -> eigenvalues in Python ~20 min"
  "stab_domR_A10"= "STABILITY eigenvalues only, A = 10, xR = 120 (domain test) ~1 h"
  "stab_A"    = "STABILITY at A = -5,0,5,10, eps = 0.2 (eigen + kick)       ~4 h"
  "stab_eps"  = "STABILITY at eps = 0.2..3.7, A = 0 (eigen + kick)         ~6 h"
  "stab_S2"   = "STABILITY, S = 2, A = -5,0,3,5 (eigen + kick)             ~4 h"
  "stab_Le2_eps" = "STABILITY, Le = 2 (exploratory), eps = 0.2..3       ~8 h"
}
$groups = @{
  "core" = @("A_eps0.2", "A_eps0.1", "eps_A0", "eps_A1", "eps_A-1")
  "fig7" = @("A_eps0.5", "A_eps1", "A_eps2", "A_eps3", "A_eps3.6")
  "eps"  = @("eps_A0", "eps_A1", "eps_A-1", "eps_A5", "eps_A10", "eps_A-5")
  "beta" = @("beta15", "beta20", "beta25")
  "S2"   = @("S2", "S2_beta20", "S2_beta30")
  "stab" = @("stab_A", "stab_eps", "stab_S2", "stab_Le2_eps")
  "check" = @("stab_smoke", "stab_check", "stab_dom_A10")
  "diag" = @("stab_diag", "stab_domR_A10", "stab_mat")
  "all"  = @($catalog.Keys | Where-Object { -not $_.StartsWith("stab_") })
}

if ($List -or (-not $Cases -and -not $Group)) {
  "Cases (time estimates for a 6-core PC with 16 GB):"
  foreach ($k in $catalog.Keys) { "  {0,-10} {1}" -f $k, $catalog[$k] }
  ""
  "Groups: " + (($groups.Keys | Sort-Object) -join ", ") + "   (core = the five most important cases)"
  return
}

$todo = @()
if ($Group) { $todo += $groups[$Group] }
if ($Cases) { $todo += ($Cases -join ",").Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ } }
$todo = $todo | Select-Object -Unique
foreach ($c in $todo) { if (-not $catalog.Contains($c)) { throw "Unknown case '$c'. Use -List." } }

$java = Join-Path $PSScriptRoot "TripleFlamePaper.java"
if (-not (Test-Path $java)) { throw "TripleFlamePaper.java not found next to this script." }
if (-not (Test-Path "$ComsolBin\comsolbatch.exe")) { throw "COMSOL not found in $ComsolBin (use -ComsolBin)." }
New-Item -ItemType Directory -Force $RunRoot | Out-Null

$pub = Join-Path $PSScriptRoot "publish_live.ps1"
$script:lastPub = Get-Date
function Publish([string]$case) {
  if ($NoPublish -or $case -notlike "stab*" -or -not (Test-Path $pub)) { return }
  try { & $pub -RunRoot $RunRoot -Quiet } catch { "[live] publishing skipped: $($_.Exception.Message)" }
  $script:lastPub = Get-Date
}
function Run-Comsol([string]$dir, [string[]]$argList, [string]$case) {
  # like Start-Process -Wait, but publishes progress every $PublishMinutes minutes meanwhile
  $p = Start-Process -FilePath "$ComsolBin\comsolbatch.exe" -WorkingDirectory $dir -NoNewWindow -PassThru -ArgumentList $argList
  while (-not $p.WaitForExit(60000)) {
    if (((Get-Date) - $script:lastPub).TotalMinutes -ge $PublishMinutes) { Publish $case }
  }
}

foreach ($c in $todo) {
  $dir = Join-Path $RunRoot $c
  $done = Join-Path $dir "${c}__DONE.txt"
  if ((Test-Path $done) -and -not $Force) { "[skip] $c (already done)"; continue }
  New-Item -ItemType Directory -Force $dir | Out-Null
  Remove-Item $done -ErrorAction SilentlyContinue      # -Force: an old marker must not count
  $src = Get-Content $java -Raw
  $src = $src -replace 'static String CASE = "[^"]*";', ('static String CASE = "' + $c + '";')
  Set-Content -Path (Join-Path $dir "TripleFlamePaper.java") -Value $src -Encoding ASCII

  $t0 = Get-Date
  "[run ] $c  started $($t0.ToString('ddd HH:mm'))  -> $dir"
  & "$ComsolBin\comsolcompile.exe" (Join-Path $dir "TripleFlamePaper.java")
  $cls = Join-Path $dir "TripleFlamePaper.class"; $log = Join-Path $dir "run.log"
  if (-not (Test-Path $cls)) { "[FAIL] $c did not compile"; continue }
  # start COMSOL with its working folder set to the case folder (relative outputs land there)
  Run-Comsol $dir @("-inputfile", "`"$cls`"", "-batchlog", "`"$log`"", "-nosave") $c
  if (-not (Test-Path $done) -and (Test-Path $log) -and
      (Select-String -Path $log -Pattern "(unknown|unrecogni[sz]ed|invalid|illegal).*nosave" -Quiet)) {
    "       (this COMSOL version rejects -nosave; rerunning without it)"
    Run-Comsol $dir @("-inputfile", "`"$cls`"", "-batchlog", "`"$log`"") $c
  }
  # safety net: collect result files COMSOL may have written elsewhere
  foreach ($where in @($PSScriptRoot, $HOME, (Join-Path $HOME "Documents"))) {
    Get-ChildItem -Path $where -Filter "${c}__*" -File -ErrorAction SilentlyContinue |
      Move-Item -Destination $dir -Force
  }
  $mins = [math]::Round(((Get-Date) - $t0).TotalMinutes)
  if (Test-Path $done) { "[ok  ] $c  finished in $mins min" }
  else { "[warn] $c  ended after $mins min without DONE marker - see $dir\run.log" }
  Publish $c
}
"All requested cases processed. Results are in $RunRoot"
