# Technical architecture
A dependency-free HTML static generator uses a central JSON content record and Python template functions invoked by a small Node build entrypoint. Runtime code is native JavaScript and CSS. The source remains editable without a third-party service. GitHub Pages runs CI, builds the static output and publishes it at /Portfolio/.

- Entrypoint: npm run build; production output: dist/.
- Route model: pre-rendered homepage, 16 project, three publication and one published dataset detail URL, custom 404; all refreshable without SPA rewrites.
- Content source: content.json, public/ static assets, provenance manifests and documentation.
- Enhancements: search/filter, show more, native gallery dialog, theme preference stored locally and read-only public GitHub API counts with fallback.
- Publication and dataset details are generated from the same content records; dataset citation downloads use checked author and DOI data.
- No backend, credentials, CMS database, cookies, analytics, or login are required.
- User-facing project, research and dataset links directly open their public sources. Contact uses the verified professional email.
