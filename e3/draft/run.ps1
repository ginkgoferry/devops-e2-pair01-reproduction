$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false

$root = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$evidence = Join-Path $PSScriptRoot "evidence"
$runs = Join-Path $evidence "runs"
$runId = Get-Date -Format "yyyyMMdd-HHmmss"
$runEvidence = Join-Path $runs "run-$runId"
$brokenTag = "nju-e3-draft-broken:20261003"
$referenceTag = "nju-e3-draft-reference:20261003"

New-Item -ItemType Directory -Force -Path $evidence | Out-Null
New-Item -ItemType Directory -Force -Path $runEvidence | Out-Null
"run-$runId" | Set-Content (Join-Path $evidence "latest-run.txt") -Encoding utf8

docker info | Out-File (Join-Path $evidence "docker-info.txt") -Encoding utf8
Copy-Item (Join-Path $evidence "docker-info.txt") (Join-Path $runEvidence "docker-info.txt")

$brokenLog = Join-Path $evidence "broken-build.log"
cmd /c "docker build -f e3/draft/Dockerfile.broken -t $brokenTag `"$root`" > `"$brokenLog`" 2>&1"
$brokenExit = $LASTEXITCODE
Add-Content (Join-Path $evidence "broken-build.log") "EXIT_CODE=$brokenExit"
Copy-Item (Join-Path $evidence "broken-build.log") (Join-Path $runEvidence "broken-build.log")
if ($brokenExit -eq 0) {
    throw "Dockerfile.broken unexpectedly succeeded"
}

$referenceLog = Join-Path $evidence "reference-build.log"
cmd /c "docker build -f e3/draft/Dockerfile.reference -t $referenceTag `"$root`" > `"$referenceLog`" 2>&1"
$referenceExit = $LASTEXITCODE
Add-Content (Join-Path $evidence "reference-build.log") "EXIT_CODE=$referenceExit"
Copy-Item (Join-Path $evidence "reference-build.log") (Join-Path $runEvidence "reference-build.log")
if ($referenceExit -ne 0) {
    throw "Dockerfile.reference failed with exit code $referenceExit"
}

$imageId = docker image inspect $referenceTag --format "{{.Id}}"
$imageId | Set-Content (Join-Path $evidence "image-id.txt") -Encoding utf8
Copy-Item (Join-Path $evidence "image-id.txt") (Join-Path $runEvidence "image-id.txt")

$runOutput = docker run --rm $referenceTag 2>&1
$runExit = $LASTEXITCODE
$runOutput | Out-File (Join-Path $evidence "container-run.log") -Encoding utf8
Add-Content (Join-Path $evidence "container-run.log") "EXIT_CODE=$runExit"
Copy-Item (Join-Path $evidence "container-run.log") (Join-Path $runEvidence "container-run.log")
if ($runExit -ne 0 -or [string]::IsNullOrWhiteSpace(($runOutput -join "`n"))) {
    throw "Functional verification failed"
}

$commit = git -C $root rev-parse HEAD
$version = "clibs-clib-c0"
"version=$version`ncommit=$commit" | Set-Content (Join-Path $evidence "pinned-version.txt") -Encoding utf8
Copy-Item (Join-Path $evidence "pinned-version.txt") (Join-Path $runEvidence "pinned-version.txt")
function Write-Sha256($path, $outputPath) {
    $hashLines = certutil -hashfile $path SHA256
    $hash = ($hashLines | Where-Object { $_ -match "^[0-9A-Fa-f]{64}$" } | Select-Object -First 1).ToLower()
    "$path  $hash" | Add-Content $outputPath
}
$hashPath = Join-Path $evidence "source-sha256.txt"
Remove-Item $hashPath -Force -ErrorAction SilentlyContinue
Write-Sha256 (Join-Path $PSScriptRoot "PINNED.json") $hashPath
Copy-Item $hashPath (Join-Path $runEvidence "source-sha256.txt")

Write-Output "DRAFT evidence completed: $runEvidence"
