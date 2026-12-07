#!/bin/bash
# Gera selo-preco-2026-<cor>.png/.webp (1120x399, fundo transparente) a partir de selo.html
cd "$(dirname "$0")"
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for c in ${@:-azul vermelho salmao roxo}; do
  "$CH" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 --virtual-time-budget=4000 \
    --window-size=1120,399 --screenshot="selo-preco-2026-$c.png" "file://$PWD/selo.html#$c" 2>/dev/null
  cwebp -quiet -q 90 -alpha_q 100 "selo-preco-2026-$c.png" -o "selo-preco-2026-$c.webp"
done
ls -la *.webp
