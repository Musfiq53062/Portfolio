# Design system

The portfolio uses a light ocean theme by default and supports dark mode. Inter, Sora and JetBrains Mono are hosted locally with their Open Font License files in `public/assets/fonts`.

- The light theme pairs a #f4f7fc background with #0f1b2d text, blue accents and green highlights.
- The dark theme pairs a #06070d background with #f4f4f8 text, lighter blues and green highlights.
- A compact introduction and four statistics precede the sections. Section links use native fragment navigation with space for the fixed header.
- Projects and certificates show three cards per row from 960px, two from 350px and one below 350px. Each grid can switch independently to one fewer column when space allows.
- A project's optional `featured` fields provide its compact title, category and summary. Featured projects appear first in source order. Full records remain on detail pages.
- A certificate's optional `highlight` fields supply its grid label. Generate a matching `-thumb.webp` from its public image at up to 400 × 260 pixels. The image viewer loads the full public copy on demand and preserves revision parameters.
- Native links work without scripts. The viewer supports zoom, arrow keys, Escape and focus restoration. Short hover transitions respect reduced motion.
