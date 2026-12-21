<#
  publish_live.ps1 - sends the latest stability results to GitHub so the status page
  ("Triple-flame paper runs") picks them up without anyone copying files by hand.

  What it does:
    1. runs make_stability_figures.py, make_kick_replay.py and stability_status.py on
       the runs folder, writing only small files (figures, tables, replay JSON, status);
    2. puts them in comsol_triple_flame\live\ of a separate clone of the repository
       (default: $HOME\Claude_Repo_live, created on first use);
    3. commits and pushes them to the work branch.
  A scheduled job in the Claude session checks that folder every few hours and copies
  what changed onto the page.

  run_paper.ps1 calls this script by itself (after each case and every 30 min while
  COMSOL runs), so normally you never start it. To push once by hand:
    .\publish_live.ps1
  Needs Git for Windows (https://git-scm.com/download/win). The first push opens a
  browser window to sign in to GitHub; after that it is silent.
#>
param(
  [string]$RunRoot = (Join-Path $PSScriptRoot "runs"),
  [string]$Repo = (Join-Path $HOME "Claude_Repo_live"),
  [string]$Branch = "claude/gracious-archimedes-vkpy4w",
  [string]$Url = "https://github.com/falmalki/Claude_Repo.git",
  [switch]$Quiet
)
# Windows PowerShell 5.1 turns anything a native program writes to stderr (Python warnings,
# git progress) into an error record; "Stop" would abort on it, so keep going and check results.
$ErrorActionPreference = "Continue"
function Say($m) { if (-not $Quiet) { "[live] $m" } }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  "[live] Git is not installed - results stay on this PC (install Git for Windows to enable the live page)"; return
}
$py = @("python", "py") | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue } | Select-Object -First 1
if (-not $py) { "[live] Python not found - nothing published"; return }
if (-not (Test-Path $RunRoot)) { Say "no runs folder yet ($RunRoot)"; return }

# 1. a clean copy of the branch (this clone holds nothing of its own)
if (-not (Test-Path (Join-Path $Repo ".git"))) {
  Say "first use: cloning the repository to $Repo"
  git clone --quiet --single-branch --branch $Branch $Url $Repo 2>&1 | Out-Null
  if ($LASTEXITCODE -ne 0) { "[live] clone failed - check the internet connection"; return }
}

function Sync { git -C $Repo fetch --quiet origin $Branch 2>&1 | Out-Null; git -C $Repo reset --quiet --hard "origin/$Branch" 2>&1 | Out-Null }

# 2. regenerate the small result files in a staging folder
$stage = Join-Path $env:TEMP "triple_flame_live"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force $stage | Out-Null
$here = $PSScriptRoot
& $py -W ignore (Join-Path $here "make_stability_figures.py") $RunRoot $stage *> (Join-Path $stage "analysis.txt")
& $py -W ignore (Join-Path $here "make_kick_replay.py") $RunRoot $stage *>> (Join-Path $stage "analysis.txt")
if (Get-ChildItem $RunRoot -Recurse -Filter "*__mat_*_K.txt" -ErrorAction SilentlyContinue) {   # stab_mat
  & $py -W ignore (Join-Path $here "stab_matrix_eigs.py") $RunRoot *>> (Join-Path $stage "analysis.txt")
}
Get-ChildItem $stage -Filter *.gif | Remove-Item -Force          # the page draws the replay itself
& $py -W ignore (Join-Path $here "stability_status.py") $RunRoot $stage (Join-Path $stage "stab_status.json") $stage "stab" *>> (Join-Path $stage "analysis.txt")
$log = Join-Path $stage "analysis.txt"     # PowerShell 5.1 writes UTF-16; store it as UTF-8
if (Test-Path $log) { $txt = Get-Content $log -Raw; [IO.File]::WriteAllText($log, $txt, (New-Object Text.UTF8Encoding $false)) }
if (-not (Test-Path (Join-Path $stage "stab_status.json"))) { "[live] status file not made - see $stage\analysis.txt"; return }

# 3. commit and push (retry if the branch moved meanwhile)
for ($try = 1; $try -le 3; $try++) {
  Sync
  $live = Join-Path $Repo "comsol_triple_flame\live"
  if (Test-Path $live) { Remove-Item $live -Recurse -Force }
  New-Item -ItemType Directory -Force $live | Out-Null
  Copy-Item (Join-Path $stage "*") $live -Recurse -Force
  git -C $Repo add -A comsol_triple_flame/live 2>&1 | Out-Null
  # stab_status.json always carries a new time stamp; publish only if something else changed
  $changed = git -C $Repo diff --cached --name-only | Where-Object { $_ -notmatch "stab_status\.json$|analysis\.txt$" }
  $statusMoved = git -C $Repo diff --cached -U0 -- comsol_triple_flame/live/stab_status.json |
                 Select-String '^[+-]\s' | Where-Object { $_ -notmatch '"updated"' }
  if (-not $changed -and -not $statusMoved) { Say "nothing new to publish"; git -C $Repo reset --quiet --hard 2>&1 | Out-Null; return }
  git -C $Repo -c user.name="triple-flame runner" -c user.email="runner@localhost" `
      commit --quiet -m "live: stability results $(Get-Date -Format 'yyyy-MM-dd HH:mm')" 2>&1 | Out-Null
  git -C $Repo push --quiet origin "HEAD:$Branch" 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { Say "published to GitHub ($((Get-ChildItem $live).Count) files); the page follows within a few hours"; return }
  Start-Sleep -Seconds (10 * $try)
}
"[live] push failed three times - results stay on this PC; the run itself is not affected"
