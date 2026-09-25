@echo off
title KIRA Dev Runner
echo ==========================================================
echo  Starting KIRA: Evidence-First Autonomous AI Task Agent
echo ==========================================================

powershell.exe -ExecutionPolicy Bypass -File "%~dp0scripts\dev.ps1"
