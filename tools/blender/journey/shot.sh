#!/bin/bash
# shot.sh in.html out.jpg [w h scale q]
S=$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell | tail -1)
"$S" --no-sandbox --hide-scrollbars --force-device-scale-factor=${5:-2} --window-size=${3:-1280},${4:-720} --virtual-time-budget=6000 --screenshot="${2%.jpg}.png" "file://$1" >/dev/null 2>&1
sips -s format jpeg -s formatOptions ${6:-86} "${2%.jpg}.png" --out "$2" >/dev/null && rm "${2%.jpg}.png"
