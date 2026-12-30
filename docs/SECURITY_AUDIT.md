# Security and privacy review
- Scope: new public portfolio only; both previous portfolio deployments and unrelated GitHub repositories retained.
- No backend/database integration, authentication, API key, private GitHub repository link or analytics.
- Browser fetches only uncredentialed GitHub public metrics, with error fallback. External links open with noopener/noreferrer. Contact is a mailto link; it does not pretend to store messages.
- Source content is escaped before rendering and outbound links are checked for HTTPS. Local asset paths are confined to known manifest assets.
- Source/HTML secret-pattern checks passed. Independent reviewer confirmed no private phone/address, credential, private project source, or private LifeOS data in reviewed site, downloadable CV, source content or images.
- Images: verified public captures, genuine supplied portrait and authentic project figures; public demo example data clearly labeled. No fake dashboard screenshots. Private files, no signed transfer URLs or access tokens in source.
- No runtime npm dependencies. Build uses Python standard library and Node; Playwright is CI-only. GitHub Pages workflow uses contents read, Pages write, id-token write (needed for artifact deployment).
- Manual source and rendered content verification plus 6 static checks and real Chromium regression; no claims of an exhaustive penetration test or all possible accessibility/browser conformance.
