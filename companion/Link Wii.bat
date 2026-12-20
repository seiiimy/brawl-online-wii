@echo off
setlocal
if exist "%~dp0LinkWii.exe" (
  "%~dp0LinkWii.exe"
) else (
  py -3.12 "%~dp0link_pc.py"
)
pause
