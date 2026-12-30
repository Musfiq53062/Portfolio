# Portfolio Website

[![GitHub Pages](https://github.com/Musfiq53062/Portfolio/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/Musfiq53062/Portfolio/actions/workflows/pages.yml)

**[Visit the live portfolio →](https://musfiq53062.github.io/Portfolio/)**

## Project overview

The source repository for a static academic and engineering portfolio. It generates a complete, responsive website from structured content and public assets, with dedicated project, research and dataset pages. The portfolio is published at the `/Portfolio/` GitHub Pages base path.

The website is the place to explore the project showcase and professional information; this README documents the implementation, development and release process.

### Website features

- Static, independently addressable detail pages and a generated sitemap, robots.txt and 404 page.
- Project search and category filtering, keyboard-accessible command palette, theme switching and image galleries.
- Responsive navigation, progressive enhancement and standalone page links that remain usable without JavaScript.
- Published research-data citations with BibTeX downloads and a downloadable public résumé.
- Public GitHub metrics and contribution telemetry, with local fallback when remote content is unavailable.
- Content escaping, restricted outbound URLs and a content security policy; no login, database, API keys or backend are required.

## Technical stack

| Layer | Technology |
| --- | --- |
| Content | JSON and repository-owned public media |
| Static generation | Python 3 standard library, invoked through a lightweight Node.js entry point |
| Presentation | Semantic HTML, CSS, native JavaScript and locally hosted fonts |
| Testing | Node.js test runner, Python, Playwright/Chromium and production HTTP/SHA-256 checks |
| Deployment | GitHub Actions and GitHub Pages |

No npm runtime dependencies or frontend framework build step are required.

## Repository structure

```text
Portfolio/
├── content.json             # Source content and verified public links
├── public/
│   ├── assets/               # Media, fonts and screenshot manifest
│   ├── documents/            # Public downloadable documents
│   ├── site.css              # Layout, typography, themes
│   ├── site.js               # Client-side enhancements
│   └── theme.js              # Theme preference handling
├── src/
│   ├── build.mjs             # Node.js build entry point
│   └── render.py             # Static HTML generator
├── tests/                    # Build, browser and deployed-site checks
├── docs/                     # Architecture, verification and audit records
└── .github/workflows/pages.yml
```

The generated website goes into `dist/`; edit the source files rather than the generated pages.

## Local development

### Requirements

- Git
- Node.js 20 or newer (CI uses Node.js 22)
- Python 3 available as `python3` on your PATH (CI uses Python 3.12)

### Clone, build and test

```bash
git clone https://github.com/Musfiq53062/Portfolio.git
cd Portfolio
npm run build
npm test
```

There is no dependency installation step for the static build.

### Preview at the correct base path

The site uses absolute `/Portfolio/` links to mirror its production URL. To preview the built pages with working navigation and assets, copy the output into a temporary server root:

```bash
python3 -c "import pathlib,shutil,tempfile; p=pathlib.Path(tempfile.mkdtemp(prefix='portfolio-preview-')); shutil.copytree('dist',p/'Portfolio'); print(p)"
```

Start a local server using the directory printed by the previous command:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory "<printed directory>"
```

Open **[http://localhost:8000/Portfolio/](http://localhost:8000/Portfolio/)**. Stop the server with Ctrl+C after previewing. Serving `dist/` directly at the domain root does not reproduce the production base path.

## Quality checks

| Check | Command | Purpose |
| --- | --- | --- |
| Static regression suite | `npm run build && npm test` | Validates generated routes, links, metadata, public-safe content and asset references |
| Browser regression suite | `python3 tests/browser_check.py` | Exercises responsive layouts, navigation, filtering, search, galleries, theme and detail routes |
| Production verification | `python3 tests/verify_production.py` | Compares deployed page and asset bytes against the current build and verifies direct URLs |

For browser tests, install Playwright in your Python environment first:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/browser_check.py
```

Linux environments may require browser system dependencies (`python3 -m playwright install --with-deps chromium`). Run the production verification only after building the same revision that is deployed.

## Deployment

GitHub Actions builds and tests the `main` branch, uploads the generated `dist/` artifact and deploys through GitHub Pages. The workflow also verifies production URLs and exact generated bytes, then records Lighthouse measurements and browser evidence.

- [Deployment workflow and run history](https://github.com/Musfiq53062/Portfolio/actions/workflows/pages.yml)
- [Production website](https://musfiq53062.github.io/Portfolio/)

## Content and maintenance

Use `content.json` for reviewed public content and `public/assets/manifest.json` for media references. Keep project status, external links and attribution accurate. Do not add private information, credentials, unpublished material or unverifiable claims to the public source. After editing, run the build and regression checks before publishing.

Further implementation and historical verification notes are available in [docs/](docs/).
