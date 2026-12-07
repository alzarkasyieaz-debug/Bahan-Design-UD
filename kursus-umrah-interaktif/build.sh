#!/bin/sh
# Bina satu fail HTML kendiri: bundel React + aplikasi, sisipkan ke dalam templat.
# Perlu: esbuild, react@18.3.1, react-dom@18.3.1 (set NODE_MODS ke folder node_modules).
set -e
cd "$(dirname "$0")"
mkdir -p .build
NODE_PATH="${NODE_MODS:?set NODE_MODS}" "$NODE_MODS/.bin/esbuild" src/main.jsx --bundle --minify --format=iife \
  --define:process.env.NODE_ENV='"production"' --jsx=automatic --target=es2019 --outfile=.build/app.js --log-level=warning
python3 - <<'PY'
js=open('.build/app.js').read().replace('</script','<\\/script')
t=open('src/template.html').read()
open('index.html','w').write(t.replace('/*APP*/',js,1))
PY
ls -la index.html
