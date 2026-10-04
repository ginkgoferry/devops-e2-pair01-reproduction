$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false

$root = (Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$evidence = Join-Path $PSScriptRoot "evidence"
$runs = Join-Path $evidence "runs"
$runId = Get-Date -Format "yyyyMMdd-HHmmss"
$runEvidence = Join-Path $runs "run-$runId"
$brokenTag = "nju-e3-draft-broken:20261003"
$referenceTag = "nju-e3-draft-reference:20261003"
$expectedStdout = "2.8.5"
$expectedBrokenText = "make: not found"

New-Item -ItemType Directory -Force -Path $evidence | Out-Null
New-Item -ItemType Directory -Force -Path $runEvidence | Out-Null
"run-$runId" | Set-Content (Join-Path $evidence "latest-run.txt") -Encoding utf8

docker info | Out-File (Join-Path $evidence "docker-info.txt") -Encoding utf8
if ($LASTEXITCODE -ne 0) {
    throw "Docker is not available"
}
Copy-Item (Join-Path $evidence "docker-info.txt") (Join-Path $runEvidence "docker-info.txt")

$dockerVersion = docker version --format "Client={{.Client.Version}}`nServer={{.Server.Version}}"
$dockerContext = docker context show
$environmentLines = @(
    "# E3 DRAFT actual environment",
    "",
    "- Host OS: $([System.Environment]::OSVersion.VersionString)",
    "- Host architecture: $([System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture)",
    "- Docker context: $dockerContext",
    "- Docker Desktop / WSL2 backend: Docker Desktop Linux engine, recorded by docker-info.txt",
    "- Container image: ubuntu:22.04",
    "- Container architecture: linux/amd64",
    "",
    "## Docker version",
    "",
    "Docker version output:",
    $dockerVersion,
    ""
)
$environmentLines | Set-Content (Join-Path $evidence "environment.md") -Encoding utf8
Copy-Item (Join-Path $evidence "environment.md") (Join-Path $runEvidence "environment.md")

function Normalize-TextFile($path) {
    $content = [IO.File]::ReadAllText($path, [Text.Encoding]::UTF8)
    $content = [regex]::Replace($content, "[ \t]+(?=\r?\n)", "")
    [IO.File]::WriteAllText($path, $content, [Text.Encoding]::UTF8)
}

$brokenLog = Join-Path $evidence "broken-build.log"
cmd /c "docker build -f e3/draft/Dockerfile.broken -t $brokenTag `"$root`" > `"$brokenLog`" 2>&1"
$brokenExit = $LASTEXITCODE
Add-Content (Join-Path $evidence "broken-build.log") "EXIT_CODE=$brokenExit"
Normalize-TextFile (Join-Path $evidence "broken-build.log")
Copy-Item (Join-Path $evidence "broken-build.log") (Join-Path $runEvidence "broken-build.log")
if ($brokenExit -eq 0) {
    throw "Dockerfile.broken unexpectedly succeeded"
}
$brokenText = [IO.File]::ReadAllText((Join-Path $evidence "broken-build.log"), [Text.Encoding]::UTF8)
if (-not $brokenText.Contains($expectedBrokenText)) {
    throw "Dockerfile.broken failed for an unexpected reason; expected '$expectedBrokenText'"
}

$referenceLog = Join-Path $evidence "reference-build.log"
cmd /c "docker build -f e3/draft/Dockerfile.reference -t $referenceTag `"$root`" > `"$referenceLog`" 2>&1"
$referenceExit = $LASTEXITCODE
Add-Content (Join-Path $evidence "reference-build.log") "EXIT_CODE=$referenceExit"
Normalize-TextFile (Join-Path $evidence "reference-build.log")
Copy-Item (Join-Path $evidence "reference-build.log") (Join-Path $runEvidence "reference-build.log")
if ($referenceExit -ne 0) {
    throw "Dockerfile.reference failed with exit code $referenceExit"
}

$imageId = docker image inspect $referenceTag --format "{{.Id}}"
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace(($imageId -join "`n"))) {
    throw "Reference image query failed"
}
$imageId | Set-Content (Join-Path $evidence "image-id.txt") -Encoding utf8
Copy-Item (Join-Path $evidence "image-id.txt") (Join-Path $runEvidence "image-id.txt")

$containerEnv = docker run --rm $referenceTag sh -c "cat /etc/os-release; uname -m; gcc --version | head -1; make --version | head -1" 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "Container environment inspection failed"
}
$containerEnv | Out-File (Join-Path $evidence "container-environment.txt") -Encoding utf8
Copy-Item (Join-Path $evidence "container-environment.txt") (Join-Path $runEvidence "container-environment.txt")

$runOutput = docker run --rm $referenceTag 2>&1
$runExit = $LASTEXITCODE
$runOutput | Out-File (Join-Path $evidence "container-run.log") -Encoding utf8
Add-Content (Join-Path $evidence "container-run.log") "EXIT_CODE=$runExit"
Copy-Item (Join-Path $evidence "container-run.log") (Join-Path $runEvidence "container-run.log")
if ($runExit -ne 0 -or (($runOutput -join "`n").Trim() -ne $expectedStdout)) {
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
Write-Sha256 (Join-Path $PSScriptRoot "ORACLE.json") $hashPath
Copy-Item $hashPath (Join-Path $runEvidence "source-sha256.txt")

Write-Output "DRAFT evidence completed: $runEvidence"
