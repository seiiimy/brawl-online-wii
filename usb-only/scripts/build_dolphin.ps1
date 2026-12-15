# Build the USB-storage Dolphin copy (MSVC, Ninja, ninja-release-x64 preset). Normal priority.
$ErrorActionPreference = "Stop"
$src = "C:\BrawlLab\usbonly\dolphin"
$build = Join-Path $src "build/release/x64"
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vs = & $vswhere -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$vcvars = Join-Path $vs "VC\Auxiliary\Build\vcvars64.bat"
cmd /c "`"$vcvars`" >nul && set" | ForEach-Object {
  if ($_ -match '^([^=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2]) }
}
Push-Location $src
try {
  if (-not (Test-Path (Join-Path $build "build.ninja"))) {
    cmake --preset ninja-release-x64 -DCMAKE_DISABLE_PRECOMPILE_HEADERS=ON -DDOLPHIN_MSVC_PCH=OFF `
      -DENABLE_AUTOUPDATE=OFF -DENABLE_ANALYTICS=OFF -DUSE_DISCORD_PRESENCE=OFF `
      -DENABLE_TESTS=OFF -DENABLE_NOGUI=OFF
    if ($LASTEXITCODE -ne 0) { throw "cmake configure failed" }
  }
  cmake --build $build --target project-plus-dolphin
  if ($LASTEXITCODE -ne 0) { throw "build failed" }
} finally { Pop-Location }
Write-Host "BUILD_OK"
