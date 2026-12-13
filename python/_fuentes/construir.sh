#!/usr/bin/env bash
# Genera y ejecuta los cuadernos de la sección Python (guarda las salidas para la web).
# Uso: bash python/_fuentes/construir.sh [c01_fundamentos ...]   (sin argumentos: todos)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
TMP="$(mktemp -d)"
cd "$AQUI"
cp "$AQUI/../utiles/"*.py "$TMP/"
[ -d "$AQUI/../datos" ] && cp -R "$AQUI/../datos" "$TMP/datos"   # copias de datos que el repositorio publica
scripts=("$@"); [ ${#scripts[@]} -eq 0 ] && scripts=(c[0-9][0-9]_*.py)
for s in "${scripts[@]}"; do
  s="${s%.py}"
  python3 "$s.py"
  nb=$(python3 -c "import $s; print($s.nb.ruta)")
  cp "$RAIZ/$nb" "$TMP/"
  (cd "$TMP" && jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$(basename "$nb")")
  cp "$TMP/$(basename "$nb")" "$RAIZ/$nb"
  echo "ejecutado: $nb"
done
rm -rf "$TMP"
