@echo off
echo Installing Python dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo Installing Playwright browser binaries
python -m playwright install chromium

echo.
echo Done.