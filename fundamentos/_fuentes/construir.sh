#!/usr/bin/env bash
# Genera y ejecuta los cuadernos de «Fundamentos de programación y datos» (guarda las salidas para la web).
# Uso: bash fundamentos/_fuentes/construir.sh [f02_estructuras ...]   (sin argumentos: todos)
# Antes reconstruye las ilustraciones interactivas (interactivos/*.mjs).
set -euo pipefail
unset CLICOLOR CLICOLOR_FORCE LS_COLORS   # salidas de ls sin códigos de color en los cuadernos
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
TMP="$(mktemp -d)"
cd "$AQUI"
python3 construir_interactivos.py
cp "$RAIZ/python/utiles/"*.py "$TMP/"                                  # ungrd.py (en Colab se descarga de GitHub)
[ -d "$RAIZ/python/datos" ] && cp -R "$RAIZ/python/datos" "$TMP/datos"
scripts=("$@"); [ ${#scripts[@]} -eq 0 ] && scripts=(f[0-9][0-9]_*.py)
for s in "${scripts[@]}"; do
  s="${s%.py}"
  python3 "$s.py"
  nb=$(python3 -c "import $s; print($s.nb.ruta)")
  cp "$RAIZ/$nb" "$TMP/"
  (cd "$TMP" && jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$(basename "$nb")")
  # Quita códigos de color ANSI de las salidas (ls en macOS los emite aunque no haya terminal)
  python3 -c "import json,re,sys; p=sys.argv[1]; d=json.load(open(p)); r=re.compile(r'\x1b\[[0-9;]*m')
for c in d['cells']:
    for o in c.get('outputs', []):
        if 'text' in o: o['text'] = [r.sub('', x) for x in o['text']] if isinstance(o['text'], list) else r.sub('', o['text'])
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1); open(p, 'a').write(chr(10))" "$TMP/$(basename "$nb")"
  cp "$TMP/$(basename "$nb")" "$RAIZ/$nb"
  echo "ejecutado: $nb"
done
rm -rf "$TMP"
