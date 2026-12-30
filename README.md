# Musfiqur Rahman — Portfolio

Static academic and software engineering portfolio built specifically for this repository. It is inspired by the editorial/section-driven design of Durjoy Saha's portfolio, while using independent code, public-safe verified evidence and the author's own imagery.

## Local development

Node 20+; no npm dependencies required.

```sh
npm run build
npm test
npm run serve
```

The deployment output is `dist/` and project URLs use `/Portfolio/`. Use the site's GitHub Pages Actions deployment, or publish the exact build output from a dedicated Pages branch. For local preview with the production base path, serve the parent directory of a symlink/copied `dist` named Portfolio.

## Structure

- `content.json`: structured source evidence, projects, research, skills, education, awards, experience.
- `public/assets/`: authentic images and screenshot manifest.
- `src/build.mjs`: generates accessible standalone HTML pages.
- `public/site.css`, `public/site.js`: presentation and progressive-enhancement interactions.
- `tests/`: regression tests for generated pages and public-safe content.
- `docs/`: design decisions and source audit (no private records).

All pages are navigable without JavaScript. The theme, filters, gallery and public GitHub counters add client-side enhancements; no secrets, API keys, database, login, analytics, or public contact form are used. Contact uses the listed public professional email.
