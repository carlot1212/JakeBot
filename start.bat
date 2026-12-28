@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Setting up for the first time...
    python -m venv .venv || goto :error
)

rem Install anything from requirements.txt that's missing (first run, or after an update).
".venv\Scripts\python.exe" -c "import discord, dotenv, certifi, tzdata; discord.ui.LayoutView" 2>nul || (
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto :error
)

".venv\Scripts\python.exe" bot.py
pause
exit /b

:error
echo Setup failed - see the message above.
pause
