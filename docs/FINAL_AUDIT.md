# Pre-deployment verification

- Generated homepage, 16 individually addressable project pages, 3 individual research pages and 2 dataset pages, custom 404, sitemap, robots and .nojekyll.
- Production base path /Portfolio/; every generated local asset and all homepage anchors verified by npm tests.
- Three individually listed conference papers with accepted/presented status, one applicant-owned published dataset and attributed separate third-party corpus.
- Planning-only projects visually marked, public-source claims inspected, private phone and CVPR private repository links excluded from output.
- 13 genuine project visuals and one user portrait. Source/visual provenance in SCREENSHOT_INVENTORY.md.
- No runtime npm dependencies; total deployment output approximately 1.1 MB.
- Actual npm run build exit 0 and npm test 6/6 pass. Browser regression available in tests/browser_check.py; local execution was blocked by missing Chromium binaries, and official Playwright download returned HTTP 403. Do not claim browser or Lighthouse tests passed until actual production verification. The regression includes responsive widths, navigation, filter, search, theme persistence, gallery and deep-route checks.

## Responsive CI repair
The first real browser CI run (52722452986) passed the earlier interaction checks, then failed the homepage horizontal overflow assertion at 320px. The narrow-layout grid tracks now use minmax(0,1fr), pertinent grid/flex children may shrink, long tokens wrap inside content panels, and compact mobile navigation/metadata spacing is explicitly bounded. No body or root overflow clipping has been added. The browser test records viewport width, actual document scroll width and overflowing element geometry/text on any recurrence. The responsive repair awaits the next real independent CI verification.

The release workflow also records independent production HTTP verification (21 direct detail routes, both citation files, genuine CV PDF and sitemap), then runs a real Lighthouse measurement against the deployed public URL. Lighthouse JSON and HTML reports are preserved as artifacts, and actual category scores are printed. The measurement job does not gate publishing based on a numeric score target; an unavailable or failed measurement is reported rather than treating it as passed.
