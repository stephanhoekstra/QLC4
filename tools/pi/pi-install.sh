#!/bin/bash
# Runs on the Pi (called by deploy.ps1): puts the custom fixtures and RGB scripts where QLC+ on Linux looks.
set -e
mkdir -p ~/.qlcplus/fixtures ~/.qlcplus/rgbscripts
cp ~/QLC4/_Fixtures/*.qxf ~/.qlcplus/fixtures/
cp ~/QLC4/_RGBScripts/*.js ~/.qlcplus/rgbscripts/
echo "Installed: $(ls ~/.qlcplus/fixtures | wc -l) fixtures, $(ls ~/.qlcplus/rgbscripts | wc -l) RGB scripts"
echo "Workspace: $(ls -l ~/QLC4/Hidden-Workspace.qxw)"
