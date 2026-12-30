# Pre-deployment verification

- Generated homepage, 16 individually addressable project pages, 3 individual research pages and one published dataset page, custom 404, sitemap, robots and .nojekyll.
- Production base path /Portfolio/; every generated local asset and all homepage anchors verified by npm tests.
- Three individually listed conference papers with accepted/presented status, one applicant-owned published dataset; Bangla NLP coursework is distinct from publication.
- Planning-only projects visually marked, public-source claims inspected, private phone and private research repository links excluded from output.
- 14 genuine project visuals and one user portrait. Source/visual provenance in SCREENSHOT_INVENTORY.md.
- No runtime npm dependencies; total deployment output approximately 1.1 MB.
- Actual npm run build exit 0 and npm test 6/6 pass. Browser regression available in tests/browser_check.py; local execution was blocked by missing Chromium binaries, and official Playwright download returned HTTP 403. Do not claim browser or Lighthouse tests passed until actual production verification. The regression includes responsive widths, navigation, filter, search, theme persistence, gallery and deep-route checks.

## Responsive CI repair
The first real browser CI run (52722452986) passed the earlier interaction checks, then failed the homepage horizontal overflow assertion at 320px. The narrow-layout grid tracks now use minmax(0,1fr), pertinent grid/flex children may shrink, long tokens wrap inside content panels, and compact mobile navigation/metadata spacing is explicitly bounded. No body or root overflow clipping has been added. The browser test records viewport width, actual document scroll width and overflowing element geometry/text on any recurrence. The responsive repair awaits the next real independent CI verification.

The release workflow also records independent production HTTP verification (20 direct detail routes and the published dataset citation file, genuine CV PDF and sitemap), then runs a real Lighthouse measurement against the deployed public URL. Lighthouse JSON and HTML reports are preserved as artifacts, and actual category scores are printed. The measurement job does not gate publishing based on a numeric score target; an unavailable or failed measurement is reported rather than treating it as passed.

## Evidence-driven performance pass (after production verification)
The first published Lighthouse report measured Performance 71, Accessibility 100, Best Practices 100, SEO 100. Mobile LCP 1,785 ms and CLS 0 were good, while TBT was 1,738 ms and the main-thread report attributed 1,920 ms to style/layout and 2,499 ms to other work. Image delivery reported 58 KiB potential savings on two 1200px project covers and the critical path included the tiny theme script plus delayed font discovery.

The next revision uses native offscreen section rendering (intrinsic block sizes and immediate fragment/focus rendering), simplifies mobile blur and shadows, preloads only first-used body and heading fonts, embeds the existing tiny theme initializer, defers the public GitHub API call until approach/focus, and uses 480px/768px responsive WebP cover thumbnails without replacing full-resolution project gallery images. The unchanged detail-page images retain their original visual provenance. No framework, analytics, fabricated metrics, or global overflow masking was added.

Final scores must be taken from the next live Lighthouse measurement; this pass does not claim a score of 95 or any unmeasured improvement.

## Final live verification
The optimized release b5f4ad12a72913b5032e78b059582fd8f61665be passed its GitHub Pages pipeline (run 52723994062), all seven static tests, real local and CI Chromium testing, and HTTP validation of its then-current detail routes, citations, CV PDF and sitemap. Verified new MATLAB project gallery in the live browser. Lighthouse actual 90 performance, 100 accessibility, 100 best practices, 100 SEO, with LCP 0.969 seconds, TBT 422 ms and no CLS. Performance target remains 5 points short; report this measured result rather than a guarantee. See DEPLOYMENT_VERIFICATION.md and INDEPENDENT_AUDIT.md. User's other repositories/sites were not modified.

## Content correction
Only the verified applicant-owned Extended Bangladesh Electricity Dataset remains in the dataset inventory. The Bangla NLP academic preprocessing project remains under projects, not publications; its external-source DOI is not promoted. The current route inventory is 16 project pages, three research pages and one published dataset page. A fresh release and verification are required for this revision.
