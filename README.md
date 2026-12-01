# Diksha Jena portfolio

The static portfolio is generated from the public profile in `data/profile.json`.
After updating the profile, run `python build.py` and commit the generated
`index.html` together with the profile changes. Preview locally with
`python -m http.server 8000`, then open http://localhost:8000.

GitHub Pages serves the root of the main branch with no build dependencies.
The companion job-applier repository uses the same public JSON with separate,
local application data.

The homepage opens on an illustrated world map. Select a landmark to zoom into
its section, and use World map to zoom back out.
