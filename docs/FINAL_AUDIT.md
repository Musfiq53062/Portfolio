# Pre-deployment verification

- Generated homepage, 16 individually addressable project pages, 3 individual research pages and 2 dataset pages, custom 404, sitemap, robots and .nojekyll.
- Production base path /Portfolio/; every generated local asset and all homepage anchors verified by npm tests.
- Three individually listed conference papers with accepted/presented status, one applicant-owned published dataset and attributed separate third-party corpus.
- Planning-only projects visually marked, public-source claims inspected, private phone and CVPR private repository links excluded from output.
- 13 genuine project visuals and one user portrait. Source/visual provenance in SCREENSHOT_INVENTORY.md.
- No runtime npm dependencies; total deployment output approximately 1.1 MB.
- Actual npm run build exit 0 and npm test 6/6 pass. Browser regression available in tests/browser_check.py; local execution was blocked by missing Chromium binaries, and official Playwright download returned HTTP 403. Do not claim browser or Lighthouse tests passed until actual production verification. The regression includes responsive widths, navigation, filter, search, theme persistence, gallery and deep-route checks.
