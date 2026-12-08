@echo off
title Trader Claude
cd /d "%~dp0"
if exist "%USERPROFILE%\.local\bin\claude.exe" set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where claude >nul 2>nul
if errorlevel 1 (
  echo.
  echo   Claude Code n'est pas encore installe sur ce PC.
  echo.
  echo   1. Ouvre PowerShell : menu Demarrer, tape PowerShell, Entree.
  echo   2. Colle cette ligne, puis Entree :
  echo.
  echo        irm https://claude.ai/install.ps1 ^| iex
  echo.
  echo   3. Ferme cette fenetre et double-clique a nouveau sur DEMARRER.
  echo.
  echo   Le detail est dans README.md, partie 1.
  echo.
  pause
  exit /b
)
call claude "demarre"
if errorlevel 1 pause
