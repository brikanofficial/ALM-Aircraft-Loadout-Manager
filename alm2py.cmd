@echo off
rem 2026-12-15: ALM's builder on Windows (Brikan's PC). Runs the venv's Python 3.10 (the cloud builder's version) in UTF-8 mode,
rem so files without an explicit encoding are read and written as on the cloud VM (Linux), not as cp1252.
rem Usage (from ALM2):  alm2py -m alm2 build   |   alm2py tools\run_tests.py   |   alm2py tools\rebuild.py
set PYTHONUTF8=1
set PYTHONDONTWRITEBYTECODE=1
"%USERPROFILE%\.venvs\alm2\Scripts\python.exe" %*
