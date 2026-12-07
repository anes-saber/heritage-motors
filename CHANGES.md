# Changes & Verification Summary

## Real Photography Imported

- Replaced all 100 dark-gradient placeholder JPGs with real, freely licensed photographs from Wikimedia Commons (25 cars × 4 photos).
- Added `tools/fetch_photos.py`, which searches Commons per model, keeps only public-domain, CC0, CC BY, and CC BY-SA files, rejects replicas/model cars/logos/engines, ranks candidates, and writes 1600 × 1200 centre-cropped JPGs to `photos/`.
- Added `credits.html`, `CREDITS.md`, and `photos/credits.json` recording the author, licence, and source URL for every photo, and linked **Photo credits** from every footer.
- Gallery labels and alt text now say “Exterior” instead of unverifiable angles (front 3/4, side, rear 3/4); “Interior” is kept only where an interior photo was actually selected for photo 4.
- Photos are compressed to roughly 300–350 KB each. `tools/fetch_photos.py --sheet` writes a contact sheet so the picks can be reviewed before publishing.

## Browser & Accessibility Test Pass

- Verified all seven pages in headless Chromium at 320, 360, 390, 768, 1024, 1440, and 1920 px: no horizontal overflow, no console errors, no failed or 4xx/5xx requests, and the fixed bottom navigation never covers the footer.
- All 100 photographs load and decode in the browser; axe-core reports zero WCAG 2.1 A/AA violations on every page.
- Interaction tests pass for gallery next/dot/pause/auto-advance, explore search, decade filters, empty state, reset, deep links, browser back/forward, card-to-detail navigation, and the checkout flow.
- Fixed two credits-page issues found during testing: licence links now have underlines instead of relying on colour alone, and long filenames wrap so the page no longer overflows by 11 px at 320 px.

## Catalogue Expansion: 5 → 25 Cars

- Replaced the original five-car catalogue with the 25 requested models: five each from **Porsche**, **Ferrari**, **Mercedes-Benz**, **Jaguar**, and **Rolls-Royce**.
- Rebuilt the Explore grid with 25 cards, `data-era`/`data-search` attributes, era chips (`Pre-war`, `1940s`, `1950s`, `1960s`, `1970s`), and live counts.
- Rebuilt the Buy page with 25 acquisition dossiers, each with an ID matching its Explore card link and `payment.html?car=<id>` checkout key.
- Updated the home page featured trio (3 of 25), hero photography, Daily Discovery link, and all metadata/Open Graph image references.
- Replaced the `js/main.js` checkout `CARS` map with all 25 models and changed the default to the 1955 Mercedes-Benz 300 SL Gullwing. Era URL restoration now accepts `prewar` and `1940s` as well as the post-war decades.
- Rewrote the Discoveries stories around the 300 SL Gullwing, E-Type Series 1, Ferrari 250 GTO, and Porsche 911 Carrera RS 2.7.
- Regenerated the placeholder photography as 100 local JPGs (`<id>-1.jpg` through `<id>-4.jpg`) and removed the 20 obsolete five-car image files. Updated the profile dossier count from 5 to 25.
- Updated `README.md` for the new 25-car data locations, photo filenames, and verification notes.

> **Historical note:** The sections below record the earlier five-car build passes. Their references to the original `300sl`, `etype`, `corvette`, `mustang`, and `911` IDs and 20 placeholder photos are preserved as build history.

## What Changed

- **Self-hosted styling (`css/style.css`):** Replaced the Tailwind Play CDN `<script>` and inline `<script id="tailwind-config">` blocks across all six pages with a single hand-authored stylesheet implementing the `DESIGN.md` color tokens, typography scale, spacing, radii, 150 ms transitions, and responsive layouts for 375 px, 768 px, and 1280 px viewports.
- **Self-hosted fonts (`fonts/`):** Downloaded and loaded WOFF2 subsets (`latin` and `latin-ext`) for **Gelasio**, **Proza Libre**, and **Source Code Pro** via `@font-face` in `css/style.css`.
- **Inline SVG iconography:** Replaced all Material Symbols icon font spans with consistent inline SVGs (`stroke="currentColor"`, `aria-hidden="true"`), including distinct icons for Home (house), Explore (compass), Buy (shopping bag), Discoveries (sparkle), and Profile (person).
- **Local placeholder photos (`photos/`):** Generated 20 landscape JPG placeholders (`1600×1200`, 44–53 KB each) named `<car>-1.jpg` through `<car>-4.jpg` for `300sl`, `etype`, `corvette`, `mustang`, and `911`, with dark neutral gradients and clear car + angle labels.
- **Navigation & internal links:** Rewrote all Stitch relative paths (`../home/Home.html`, etc.) to `index.html`, `explore.html`, `buy.html`, `payment.html`, `discoveries.html`, and `profile.html`. Added the shared header, shared footer, skip link, and 5-destination `.bnav` (with `aria-current="page"` and `env(safe-area-inset-bottom)` clearance) to every page—including `payment.html`.
- **CSS slideshow (`index.html`, `explore.html`):** Added `:focus-visible` alongside `:hover` and `:active` for the 4-second CSS slideshow, kept `.slide__label` visible on every layer, ensured Photo 1 displays when idle, and verified `@media (prefers-reduced-motion: reduce)` disables animation.
- **Shared vanilla JS (`js/main.js`):** Consolidated all client-side behavior into `js/main.js` loaded with `<script src="js/main.js" defer></script>` at the end of `<body>` on every page (removing inline `<script>` blocks from `explore.html` and `payment.html`). `js/main.js` dynamically sets `aria-current="page"` on `.bnav__link` from the URL (mapping `payment.html` to `buy.html`), powers the Explore decade filter chips (`aria-pressed` + `.is-active`) and `?q=` search, populates `payment.html` from `?car=` (defaulting to `300sl`), and checks required/pattern fields before showing an in-page `#form-feedback` message under the checkout form.
- **Verification comments & data alignment:** Used Stitch `buy.html` as the single source of truth for all 5 cars, kept Original list/base price separate from sample asking price, and added `<!-- verify: ... -->` comments on unverified prices/specs plus `<!-- Placeholder: confirm founding year "EST. 1954" -->` in every header.

## Refinement Pass

- **Repository hygiene:** The site now lives in its own Git repository under `heritage-motors/` with a `.gitignore`. The original Stitch zip/extracted folder and the stale parent README moved to `_IHM-TP-archive/` outside the deliverable; `unslop/` was left untouched.
- **Documentation:** Consolidated to one `README.md` in the deliverable, removed the incorrect "no JavaScript" description, documented `js/main.js`, added "Run locally" instructions, and removed the nonexistent `components/` references from `DESIGN.md`.
- **Head metadata:** Added a meta description, `favicon.svg`, Open Graph/Twitter tags, and `theme-color` to all six pages. Social URLs use the placeholder `heritagemotors.example` domain.
- **Images:** Added `width="1600" height="1200"` and `decoding="async"` to every photo, `loading="lazy"` to below-fold images, and `fetchpriority="high"` to the home hero.
- **Accessibility:** Added `tabindex="-1"` to `<main>` and static `aria-current="page"` to every page's bottom navigation; the existing JavaScript recalculates it as a fallback.
- **Galleries:** Replaced whole-card links with a titled link plus prev/next buttons, dots, and a pause/play control. Duplicate slide photos are `alt="" aria-hidden="true"`, the card keeps one short accessible name, and CSS hover/focus animation remains as the no-JavaScript fallback.
- **Checkout:** Added per-field error messages linked with `aria-describedby`, retained the `role="status"` summary, and hid the form behind a clear JavaScript-required notice when scripting is disabled.
- **Explore filters:** Converted decade chips to real links (`explore.html?era=1960s`), kept live client-side filtering as an enhancement, and synchronized `?era=`/`?q=` with `pushState`/`replaceState` and `popstate` for Back/Forward.
- **Inline styles:** Removed all 11 inline `style` attributes and replaced them with stylesheet classes.

## What Was Removed

- Tailwind Play CDN (`https://cdn.tailwindcss.com`) and inline Tailwind config scripts from all 6 pages.
- Google Fonts `<link>` tags for Gelasio, Proza Libre, Source Code Pro, and Material Symbols Outlined.
- All `https://lh3.googleusercontent.com/...` image URLs.
- Broken Stitch `../<folder>/<Page>.html` navigation links and Stitch `data-stitch-vh` / `data-component-*` / `data-design-text-token` metadata attributes.
- Outdated README claims (e.g., Tailwind/no-JS layout description and `../` folder references).

## Stitch vs. README Conflicts & Resolutions

1. **Typography (Gelasio / Proza Libre / Source Code Pro vs. Georgia / system sans-serif):** Resolved in favor of `DESIGN.md` (look & feel), self-hosting Gelasio, Proza Libre, and Source Code Pro in `fonts/` with Georgia/system-ui fallbacks.
2. **Porsche 911 model mismatch (1973 911 Carrera RS vs. 1964 911):** Stitch `explore.html`, `buy.html`, `payment.html`, and `discoveries.html` consistently use the **1973 Porsche 911 Carrera RS** (`1970s`, `2.7L flat-six (MFI)`, `210 hp @ 6,300 rpm`, `~$11,000` original list, `$540,000` asking figure), whereas the original README referenced a 1964 911. Preserved Stitch `buy.html`'s 1973 Carrera RS data as instructed, flagged the mismatch in HTML comments, `README.md`, and this summary.
3. **Explore card copy differences:** Stitch `explore.html` shortened the Mustang, 911, and engine subtitles compared to `buy.html`. Aligned all cards on `index.html` and `explore.html` to match `buy.html` verbatim.
4. **Bottom navigation on `payment.html`:** Stitch omitted `.bnav` on `payment.html`; added `.bnav` with `Buy` marked `aria-current="page"` while keeping the contextual **Back to Buy** bar, satisfying the requirement that the 5-item bottom nav appear on every page.
5. **Explore search behavior:** Original README stated `?q=` does not filter without a backend; added minimal progressive-enhancement vanilla JS so `?q=` and era chips filter the 5 static cards cleanly client-side.

## Items Still Requiring Real Data, Photos, or Confirmation

- **Real vehicle photography:** Replaced with free-licensed Wikimedia Commons photos (see `CREDITS.md`). Review each pick visually before publishing; a few cars may lack a true interior shot, in which case photo 4 uses a fourth exterior.
- **Historical & market pricing:** Verify approximate original list prices (`~$6,820` 300 SL, `~$5,595` E-Type, `~$11,000` 911 RS) and replace all placeholder asking prices (`$1,420,000`, `$165,000`, `$118,000`, `$48,500`, `$540,000`) and enclosed transport fee (`$2,400`).
- **Specifications & copy:** Confirm DIN/SAE power figures, the 1973 911 Carrera RS vs. 1964 911 choice, the `"EST. 1954"` founding year placeholder, and `"Good evening, Collector"` / `"Clara Lindqvist"` profile details.
- **Contact & backend:** Replace `concierge@heritagemotors.example` in `buy.html` and connect `payment.html` / `profile.html` to real backend services before launch.

## Verification & What Could Not Be Verified

- **Verified in headless Chromium (via local HTTP server) & static audits:**
  - Zero console errors, JS exceptions, HTTP 4xx/5xx responses, or broken images across all 6 pages at `375px`, `768px`, and `1280px` widths, the `320px` reflow baseline, and 200% zoom (`1280px → 640px`, `768px → 384px` CSS).
  - Zero horizontal overflow and `body` bottom padding (`72px`) greater than `.bnav` height (`69px`) on all tested widths.
  - All 10 self-hosted WOFF2 font faces loaded; zero external `http://`, `https://`, or `googleapis` references remain.
  - All 5 `?car=` checkout parameters, missing/invalid fallback, HTML5 validation on empty and invalid inputs, per-field `aria-describedby` errors, and valid form submission verified.
  - Gallery prev/next, dot, pause/play, hover, focus, and `prefers-reduced-motion: reduce` behaviour verified; the CSS-only fallback remains for no-JavaScript visitors.
  - Explore `?era=`/`?q=` deep links, URL updates, live filtering, reset, and Back/Forward state restoration verified with and without JavaScript.
- **Could not be verified automatically:**
  - Real touch-and-hold (`:active`) gesture and `env(safe-area-inset-bottom)` notch padding on a physical mobile device (iOS Safari / Android Chrome).
  - Real `mailto:` client launch when clicking "Ask a question" on `buy.html`.
  - Real vehicle photography visual fit (checks run against free-licensed Wikimedia Commons photos; composition and exact model variant still need a human eye).

## Design and accessibility pass

- Form and search input borders now use `--outline` (about 4:1 on paper, previously about 1.5:1), with the 8 px radius from DESIGN.md.
- Gallery dots enlarged from 20 px to 24 px.
- Explore: moving focus to the search field after "Reset filters", so keyboard focus is not lost.
- Explore cards: the Pause control is icon-only; the previous/next arrows fade in on hover or focus for pointer users and stay visible on touch screens.
- Desktop navigation is a compact floating pill instead of a full-width phone-style bar.
- Viewport meta adds `viewport-fit=cover`; the sticky header adds a matching top safe-area inset for notched devices.
- Hero greeting changed from a fixed "Good evening" to "Welcome, Collector".
- Added `tools/import_photos.py` to crop and name real car photos for `photos/`.
