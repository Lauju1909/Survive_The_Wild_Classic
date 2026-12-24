#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "Building Survive The Wild Classic for Linux..."
python3 -m pip install -r requirements.txt
python3 -m PyInstaller --noconfirm --clean --onefile \
    --name "Survive_The_Wild_Classic_Linux" \
    --add-data "assets:assets" \
    main.py

echo "Build complete: dist/Survive_The_Wild_Classic_Linux"
