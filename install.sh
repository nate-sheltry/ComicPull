#!/bin/bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python -m playwright install

echo "Installing Playwright browser binaries..."
python3 -m playwright install chromium
python3 -m playwright install-deps chromium