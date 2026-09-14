# =====================================================================
#  setup-repo.ps1  —  build and push the reproducibility repository
#  Run in PowerShell:   .\setup-repo.ps1
#  Requires: git, GitHub CLI (gh) logged in via `gh auth login`.
# =====================================================================

# ---------- 1. EDIT THESE THREE LINES ----------
$Root     = "D:\qc-eol-recoverability"     # local folder to create
$RepoName = "qc-eol-recoverability"        # GitHub repository name
$Visible  = "public"                       # "public" or "private"
# ------------------------------------------------

$ErrorActionPreference = "Stop"

# ---------- 2. create folder structure ----------
$dirs = @("model", "scripts", "scripts\figures", "data", "paper", "paper\figures")
foreach ($d in $dirs) { New-Item -ItemType Directory -Force -Path (Join-Path $Root $d) | Out-Null }
Write-Host "Folder structure created at $Root" -ForegroundColor Green

# ---------- 3. manifest: every file that must be in place ----------
# Unzip repo-package.zip into $Root first (README, .gitignore, requirements, scripts/).
# Then copy the rest of these in from wherever you keep them.
$manifest = @(
  "README.md",
  ".gitignore",
  "requirements.txt",
  "scripts\recoverability_sweep.py",
  "scripts\montecarlo.py",
  "model\eol-model.zip",                       # <- openLCA JSON-LD export
  "data\cordier-qc-bom-eol.xlsx",              # <- reconciled BOM
  "data\eol-sensitivity-analysis.xlsx",        # <- sensitivity workbook
  "data\eol-results-log.md",                   # <- results log
  "paper\paper-revised.tex",                   # <- manuscript (rename if yours differs)
  "paper\references.bib",
  "paper\figures\fig1-boundary-scenarios.png",
  "paper\figures\fig2-composition.png",
  "paper\figures\fig3-recoverability.png",
  "paper\figures\fig4-code-choice.png",
  "paper\figures\fig5-montecarlo.png",
  "paper\figures\fig-hardware.png"
)

$missing = @()
foreach ($f in $manifest) {
  $p = Join-Path $Root $f
  if (Test-Path $p) { Write-Host "  OK      $f" -ForegroundColor DarkGreen }
  else              { Write-Host "  MISSING $f" -ForegroundColor Red; $missing += $f }
}
if ($missing.Count -gt 0) {
  Write-Host "`n$($missing.Count) file(s) missing. Copy them into $Root and re-run." -ForegroundColor Yellow
  exit 1
}
Write-Host "`nAll files present." -ForegroundColor Green

# ---------- 4. sanity: re-run the analytical scripts so figures match code ----------
Push-Location (Join-Path $Root "scripts")
Write-Host "`nRunning recoverability_sweep.py ..." -ForegroundColor Cyan
python recoverability_sweep.py
Write-Host "Running montecarlo.py ..." -ForegroundColor Cyan
python montecarlo.py
Pop-Location

# ---------- 5. git init + first commit ----------
Push-Location $Root
if (-not (Test-Path ".git")) { git init -b main | Out-Null }
git add -A
git commit -m "Reproducibility package: openLCA model, scaling model, Monte Carlo, data, manuscript" | Out-Null
Write-Host "Committed." -ForegroundColor Green

# ---------- 6. create the GitHub repo and push ----------
$ghOk = Get-Command gh -ErrorAction SilentlyContinue
if ($ghOk) {
  gh repo create $RepoName --$Visible --source . --push --description "End-of-life material recoverability of superconducting quantum computers (openLCA + scaling model + Monte Carlo)"
  $url = gh repo view --json url -q .url
  Write-Host "`nPushed. Repository URL:" -ForegroundColor Green
  Write-Host "  $url" -ForegroundColor White
  Write-Host "`nPaste this URL into the last sentence of Section 3.6 (Model Verification and Reproducibility)." -ForegroundColor Yellow
} else {
  Write-Host "`nGitHub CLI (gh) not found. Create the repo manually at https://github.com/new, then run:" -ForegroundColor Yellow
  Write-Host "  git remote add origin https://github.com/<your-username>/$RepoName.git"
  Write-Host "  git push -u origin main"
}
Pop-Location
