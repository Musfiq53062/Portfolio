# Production verification — 30 December 2026

- Repository: https://github.com/Musfiq53062/Portfolio
- Production: https://musfiq53062.github.io/Portfolio/
- First successful code deployment: 602fb49beef30b600ac632ca1a11231ebabcfefb
- GitHub Actions run: https://github.com/Musfiq53062/Portfolio/actions/runs/52722997615
- Build, deployment and production verification completed successfully. The earlier failed 320px viewport check was addressed before deployment; the successful run passed genuine Chromium regression without masking overflow.
- Static tests: 6/6. Chromium widths 320, 360, 375, 390, 430, 768, 1024, 1280, 1440 and 1920 px, filters/search/show-more, persistent theme, mobile nav, gallery, all 21 detail routes, citations, fallback and 0 JS errors. Independent local rerun also passed.
- Production HTTP verified: homepage, 21 detail pages, two dataset BibTeX downloads, CV PDF and sitemap.
- Browser visual review: public home displayed genuine user portrait, three individually listed accepted/presented conference records, dataset ownership distinctions and project summaries. Live project search returned PawSight; its detail URL opened correctly, and gallery next/Escape worked. Public site is read-only.
- CI screenshots: https://github.com/Musfiq53062/Portfolio/actions/runs/52722997615/artifacts/18227834863
- Lighthouse JSON/HTML report: https://github.com/Musfiq53062/Portfolio/actions/runs/52722997615/artifacts/18228803238

## Measured initial production Lighthouse mobile lab test

| Category | Score |
|---|---:|
| Performance | 71 |
| Accessibility | 100 |
| Best practices | 100 |
| SEO | 100 |

LCP 1.8 s, CLS 0, TBT 1,740 ms, total transferred 191 KiB; performance remains below the 95 target. Main-thread style/layout and unattributed work drive the measured blocking time. A single optimization pass is underway; these are actual baseline measurements, not predicted results or field data.
