#!/usr/bin/env bash
# Publica el sitio en GitHub Pages: https://<usuario>.github.io/
# Se niega mientras datos.toml tenga algo marcado FALTA. Correrlo otra vez solo actualiza la página.
set -euo pipefail
cd "$(dirname "$0")"
python3 generar.py --revisar
python3 generar.py
USUARIO=$(gh api user --jq .login)
REPO="$USUARIO.github.io"
git add -A
git diff --cached --quiet || git commit -qm "Actualiza el sitio"
if ! gh repo view "$USUARIO/$REPO" >/dev/null 2>&1; then
  gh repo create "$USUARIO/$REPO" --public --description "Asistentes de WhatsApp para negocios: página, aviso de privacidad y borrado de datos" >/dev/null
  echo "✓ repositorio $REPO creado"
fi
git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$USUARIO/$REPO.git"
git push -q -u origin principal
if ! gh api "repos/$USUARIO/$REPO/pages" >/dev/null 2>&1; then
  gh api -X POST "repos/$USUARIO/$REPO/pages" -f "source[branch]=principal" -f "source[path]=/docs" >/dev/null
  echo "✓ GitHub Pages activado"
fi
echo "✅ Publicado (tarda 1-2 min en verse): https://$REPO/"
echo "   Aviso de privacidad:  https://$REPO/privacidad.html"
echo "   Borrar datos:         https://$REPO/eliminacion-datos.html"
echo "   Términos:             https://$REPO/terminos.html"
