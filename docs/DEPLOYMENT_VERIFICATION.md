# Production verification — 30 December 2026

- Repository: https://github.com/Musfiq53062/Portfolio
- Production: https://musfiq53062.github.io/Portfolio/
- First successful code deployment: 602fb49beef30b600ac632ca1a11231ebabcfefb
- GitHub Actions run: https://github.com/Musfiq53062/Portfolio/actions/runs/52722997615
- Build, deployment and production verification completed successfully. The earlier failed 320px viewport check was addressed before deployment; the successful run passed genuine Chromium regression without masking overflow.
- Static tests: 6/6. Chromium widths 320, 360, 375, 390, 430, 768, 1024, 1280, 1440 and 1920 px, filters/search/show-more, persistent theme, mobile nav, gallery, all then-current detail routes, citations, fallback and 0 JS errors. Independent local rerun also passed.
- Production HTTP verified: homepage, the then-current detail pages and dataset citations, CV PDF and sitemap.
- Browser visual review: public home displayed genuine user portrait, three individually listed accepted/presented conference records, the publication dataset inventory and project summaries. Live project search returned PawSight; its detail URL opened correctly, and gallery next/Escape worked. Public site is read-only.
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

## Optimized production release

- Deployed code commit: b5f4ad12a72913b5032e78b059582fd8f61665be
- [Final CI/CD run 52723994062](https://github.com/Musfiq53062/Portfolio/actions/runs/52723994062): build, deployment and verify-production all successful.
- Seven static regression checks passed; real Chromium regression passed again (ten viewport widths, search/filter/show more, persistent theme, mobile navigation, gallery, direct project/research/dataset routes, deferred GitHub metric request/fallback and no JavaScript errors). Independent packaged Chromium run also passed.
- Production checks passed for the homepage, the then-current detail pages and citation files, CV PDF and sitemap. New data communication gallery checked in the live browser.
- Lighthouse optimized mobile lab run (13.9.1) reported Performance **90**, Accessibility **100**, Best Practices **100**, SEO **100**. LCP and FCP 0.969s; Speed Index 1.317s; TBT 422ms; CLS 0; total transferred 101 KiB. Performance improved 19 points and initial transfer decreased from 191 KiB, but 95 target remains unmet. No claim of field performance or full WCAG certification.
- [Final Lighthouse report artifact](https://github.com/Musfiq53062/Portfolio/actions/runs/52723994062/artifacts/18229123156).
- Accurate content: 16 project case studies, 3 individual accepted/presented paper pages, 1 verified owned published dataset; the current dataset inventory has been narrowed to that publication, 4 recognition records (some applicant-confirmed), 14 authentic evidence visuals across six projects, genuine portrait. Previous portfolio sites and unrelated repositories were unchanged.

Remaining limits: obtain additional real screenshots on compatible safe environments, verify missing ICCIT proceedings DOIs and certificate artifacts, expand testing in Firefox/WebKit and actual devices, and further tune TBT toward the 95 Lighthouse target. The public site currently functions; the independent assessment reflects the limitations honestly.

Current correction is pending deployment: one applicant-owned published dataset page and citation, 20 direct detail routes. Historical results above refer to their corresponding deployed revisions, not this unmeasured correction.

## Template and dataset correction

Code revision 17d2ff4ee29162c4b50e3d6b37e0821fdad6b5d7, [run 52725592576](https://github.com/Musfiq53062/Portfolio/actions/runs/52725592576): build, deployment and production verification all passed. The live site uses the adapted editorial template with Sora/Inter typography, compact floating navigation, circular portrait, separate statistics, image-led project cards and keyboard search. The portfolio now lists exactly one owned published dataset. Production HTTP verified the homepage, 20 detail pages, one dataset citation, CV and sitemap. The removed dataset's former URL returned HTTP 404. Live browser confirmed the sole dataset card and working search.

Independent pre-release content verification and a fresh archive of the 63 tracked repository files showed no unrelated profile information, removed dataset identifiers, private contact details or private research repository URL in the current files. Current files are clean; normal historical Git commits are retained.

Lighthouse measured 91 Performance, 96 Accessibility, 100 Best Practices, 100 SEO. The accessibility failure was an unnamed mobile monogram home link (the text is hidden on narrow viewports); it has been corrected with a descriptive accessible name and a new static regression assertion. Next workflow remeasures the patched production site.

### Final accessibility-corrected release

Deployed code commit: 14a5f79aa24fa82c5b4efdaaae455afb3b7ae589. [Final pipeline 52726027551](https://github.com/Musfiq53062/Portfolio/actions/runs/52726027551): all three jobs completed successfully. Eight static tests and real Chromium interaction/viewport checks passed. Live homepage HTTP 200, named mobile home link present, exactly one dataset card, removed page HTTP 404. Production verified all 20 detail routes, one citation, CV and sitemap.

Final measured Lighthouse scores: **Performance 91; Accessibility 100; Best Practices 100; SEO 100** (agentic browsing 100). [Actual measurement artifact](https://github.com/Musfiq53062/Portfolio/actions/runs/52726027551/artifacts/18230287146). Performance target 95 remains unmet. All other portfolio sites and repositories remain unchanged.

## Five-round follow-up audit
The corrected code release fca9667a4de77ab4de6cd85711acfa40da6b9312 passed all three jobs in [workflow 52729191045](https://github.com/Musfiq53062/Portfolio/actions/runs/52729191045). See [FIVE_ROUND_AUDIT.md](FIVE_ROUND_AUDIT.md) for the individual findings, remedies, regression checks and remaining limitations. Final Lighthouse lab scores: 91 Performance / 100 Accessibility / 100 Best Practices / 100 SEO / 100 Agentic Browsing. The 95 Performance goal remains outstanding.
