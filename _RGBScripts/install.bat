@echo off
rem Copies the custom RGB scripts to the QLC+ user folder. Restart QLC+ afterwards.
if not exist "%USERPROFILE%\QLC+\RGBScripts" mkdir "%USERPROFILE%\QLC+\RGBScripts"
copy /Y "%~dp0*.js" "%USERPROFILE%\QLC+\RGBScripts\"
echo Done. Restart QLC+.
