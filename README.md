# Vorio

Static site for vorioadvisory.com on GitHub Pages. Deploys from `main` through `.github/workflows/pages.yml`.

The pages are generated from the VORIO Figma designs ("Vorio — Website v2 · …" frames and the service-page drafts).

- Edit copy, prices, links, proof and team in `tools/build.py` (SETTINGS block) and `tools/services_data.py`.
- Rebuild: `python3 tools/build.py`, then commit the generated `.html` files and `sitemap.xml`.
- Styles: `assets/vorio.css`. Forms post to FormSubmit, which emails elijah@vorioadvisory.com (the first submission sends an activation email that must be clicked once).
