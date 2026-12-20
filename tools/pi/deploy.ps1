# Copy the show from this PC (C:\QLC4) to the Raspberry Pi and install the custom files there.
# Run from C:\QLC4 after `git pull`:  powershell -ExecutionPolicy Bypass -File tools\pi\deploy.ps1
param([string]$Pi = "hiddentropics@192.168.178.79")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
ssh -o BatchMode=yes $Pi "mkdir -p ~/QLC4/_Fixtures ~/QLC4/_RGBScripts ~/QLC4/tools/pi"
scp -q "$root\Hidden-Workspace.qxw" "${Pi}:QLC4/"
scp -q "$root\_Fixtures\*.qxf" "${Pi}:QLC4/_Fixtures/"
scp -q "$root\_RGBScripts\*.js" "${Pi}:QLC4/_RGBScripts/"
scp -q "$root\tools\pi\pi-install.sh" "${Pi}:QLC4/tools/pi/"
ssh -o BatchMode=yes $Pi "bash ~/QLC4/tools/pi/pi-install.sh"
