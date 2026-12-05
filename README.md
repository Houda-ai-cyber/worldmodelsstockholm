# worldmodelsstockholm.se

Website of World Models Stockholm, served by GitHub Pages from `main` (custom domain in `CNAME`, DNS on Cloudflare).

- `index.html`: home page with the live 3D stage (`assets/wms.js`, built from `tools/3d/main.js` with `bun build tools/3d/main.js --outfile assets/wms.js --minify --format iife`, three.js 0.170).
- Inner pages (Events, Learn, Join, 404) and `sitemap.xml` are generated: edit `tools/build_pages.py`, then run `python3 tools/build_pages.py`.
- `llms.txt` summarises the site for AI assistants.
