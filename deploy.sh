#!/usr/bin/env bash
# Publica docs/ en la rama gh-pages (GitHub Pages la sirve sola, sin tocar ajustes).
set -euo pipefail
cd "$(dirname "$0")"
TMP=$(mktemp -d)
cp -r docs/. "$TMP"/
cd "$TMP"
git init -q -b gh-pages
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "Publicar web ($(date -u +%F))"
git push -f "$(git -C "$OLDPWD" remote get-url origin)" gh-pages
rm -rf "$TMP"
