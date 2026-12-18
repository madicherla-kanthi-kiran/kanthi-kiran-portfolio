<#
.SYNOPSIS
Creates clean source release .zip archives (via git archive) for all local repositories without .git metadata, build caches, or secrets.
#>
param(
  [string]$ScratchRoot = (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)),
  [string]$OutDir = ""
)

if (-not $OutDir) {
  $OutDir = Join-Path $ScratchRoot "_release_zips"
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$repos = @(
  "kanthi-kiran-portfolio",
  "nexus-ai-workspace",
  "visionforge-inspection",
  "devflow-platform",
  "Honeywell_ECO",
  "Ziptrrip-Todo-Application",
  "rag-search-engine",
  "ai-agent-orchestrator",
  "quantum-optimizer-lab",
  "mlops-drift-gate",
  "cloud-native-platform"
)

foreach ($r in $repos) {
  $repoPath = Join-Path $ScratchRoot $r
  if (Test-Path (Join-Path $repoPath ".git")) {
    $zipPath = Join-Path $OutDir "$r-main.zip"
    git -C $repoPath archive --format=zip --output="$zipPath" HEAD
    if ($LASTEXITCODE -eq 0) {
      $sizeKb = [Math]::Round((Get-Item $zipPath).Length / 1KB, 1)
      Write-Output "OK $r-main.zip ($sizeKb KB)"
    }
  }
}
