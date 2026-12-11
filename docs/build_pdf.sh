#!/bin/sh
# Builds Timeyan_Dizajn_Igre.pdf from timeyan.html using headless Chrome.
cd "$(dirname "$0")"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --no-pdf-header-footer --virtual-time-budget=5000 \
  --print-to-pdf="Timeyan_Dizajn_Igre.pdf" "file://$PWD/timeyan.html" 2>/dev/null
echo "PDF: $PWD/Timeyan_Dizajn_Igre.pdf"
