# Five-round quality audit — 30 December 2026

Scope: this portfolio only. The existing visual design, individual research records, project evidence and one co-published dataset are unchanged. No new personal data was published.

| Round | Finding | Repair | Static checks after round |
| --- | --- | --- | --- |
| 1 | The mobile breakpoint extended to 950px while the positioned menu and no-script fallback stopped at 900px; the skip target was not focusable. | Aligned responsive navigation rules, restored no-script navigation, added explicit keyboard focus and Escape/resize/outside-click handling. | 9 passed |
| 2 | Global search omitted GitHub and Experience, searched titles only, and supported only one downward keyboard move. Show-more could lose keyboard focus on the last page. | Indexed all main sections and project technologies, supported multi-word matching and keyboard traversal, and focused the newly revealed project. | 10 passed |
| 3 | The public GitHub counts lacked a request deadline, rejected neither partial nor invalid numeric payloads, and had no retry. | Added eight-second timeout, integer validation, explicit retry, accessible status and uncredentialed no-referrer requests. | 11 passed |
| 4 | HTTPS checking did not reject userinfo or malformed/ambiguous URLs; no browser content policy was present. | Hardened link and contact validation, validated related-project references, added a restrictive CSP with hashes for the two intended inline scripts, and no-referrer policy. | 12 passed |
| 5 | Production checks could pass a previous revision containing identical titles. | Rebuild expected output in the verification job and compare exact SHA-256 bytes for the homepage, all 20 details, citation, CV, sitemap, CSS, JS, favicon and robots. | 13 passed |

Each round rebuilt the generated site and reran the cumulative static suite. The final browser suite additionally exercises mobile breakpoints at 925 and 950px, keyboard navigation and focus, technology search, GitHub failure and successful retry, and navigation with JavaScript disabled. CI gates the deployment on browser tests, then checks the actual public bytes. Lighthouse is measured separately after deployment.

Remaining recommendations: measure fresh Lighthouse lab performance (prior release scored 91), test actual Safari/Firefox devices, obtain additional authentic screenshots if available, and update paper publication status only when proceedings evidence exists. Security controls reduce risk but do not constitute a penetration test. No unsupported claims of real-world performance or universal browser compatibility.


## Release regression correction
The first audited release passed all static and Chromium checks and exact production byte verification. Lighthouse reported performance 93, accessibility 100 and best practices 100, but SEO decreased to 92 and agentic browsing to 50. The diagnostic identified CSP rejecting same-origin crawler-resource requests, not invalid robots.txt syntax. Allowing same-origin connections alongside the explicitly permitted GitHub API preserves the restrictive script policy and enables crawler-resource discovery. The tests were updated accordingly and the corrected release must be measured again.

The public outbound link check returned HTTP 200 for 24 of 26 unique HTTP destinations after retry. LinkedIn and Roboflow rejected automated requests; no broken destination was established for those two.

## Final verified result
- Code release: fca9667a4de77ab4de6cd85711acfa40da6b9312.
- [Production workflow 52729191045](https://github.com/Musfiq53062/Portfolio/actions/runs/52729191045): build, deploy and exact production verification all succeeded.
- The full cumulative local static suite passed 13/13. Real Chromium checks passed locally and in CI, including 12 homepage widths from 320 to 1920px, all 20 detail pages, keyboard navigation, theme, gallery, project filters, search, no-script fallback and public metrics retry. No JavaScript errors recorded.
- Production SHA-256 comparisons passed; the homepage, 20 detail routes, dataset citation, searchable CV, sitemap, CSS, JavaScript, favicon and robots match the build.
- [Final Lighthouse measurement](https://github.com/Musfiq53062/Portfolio/actions/runs/52729191045/artifacts/18231593763): performance 91, accessibility 100, best practices 100, SEO 100 and agentic browsing 100. Same-origin crawler-resource regression resolved. Performance varies between lab runs (93 before the correction, 91 after); the 95 target remains unachieved.
- All 16 projects, three accepted/presented conference papers, one published dataset and approved visual design remain unchanged.
