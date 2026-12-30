# Design system

The adapted visual system uses a light ocean default, dark alternative, prominent portrait, two-line name, monospaced role, floating pill navigation, numbered editorial section headers, screenshot-first project grid, category count/filter controls, individual conference entries and research summary, live public GitHub panel, timeline and contact layout. The implementation uses self-hosted OFL licensed Inter, Sora and JetBrains Mono (license files in public/assets/fonts).

- Light base: #f4f7fc, ink #0f1b2d, accent #1d4ed8 / #0369a1, success #047857.
- Dark base: #06070d, ink #f4f4f8, accent #7db7ff / #38bdf8, success #34d399.
- Responsive layout: 3-up project grid above 900px, 2-up at tablet widths, single-column at 600px and below; hero and nav collapse for smaller viewports.
- Keyboard controls: native button/input/link semantics; visible focus state, skip link; native dialog with gallery navigation and Escape/focus restoration.
- Motion limited to short hover transitions; reduced-motion supported.
- Actual screenshot cards are distinguished from no-public-image states, planning concepts, and research outputs.

The shared template layout and styling components were adapted for this static portfolio, including the 860px floating navigation, full-height split hero, conic photo ring, numbered headings, 16:10 project cover cards, icon-led stat tiles, status-rule research panels and keyboard search. Sora, Inter and JetBrains Mono are locally hosted with their respective Open Font License files. Motion is constrained to preserve usability and performance.
