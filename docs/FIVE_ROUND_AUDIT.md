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
