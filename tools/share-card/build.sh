#!/bin/bash
# Draws card.html into public/social-preview.jpg, the picture shown when someone shares a link to the site.
set -e
cd "$(dirname "$0")"
../blender/journey/shot.sh "$PWD/card.html" "$PWD/../../public/social-preview.jpg" 1200 630 1 88
sips -g pixelWidth -g pixelHeight ../../public/social-preview.jpg | tail -2
