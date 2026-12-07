---
name: "Heritage Motors — Editorial Vintage"
description: "Warm paper-and-ink editorial design system for browsing and acquiring classic automobiles."
---

## Overview

Heritage Motors is a classic-car marketplace and editorial journal built for collectors, enthusiasts, and first-time vintage buyers. The visual direction pairs warm archival paper surfaces with deep charcoal ink and a burnished rust accent, evoking printed motoring monographs and auction catalogues rather than high-gloss tech storefronts. Every screen favors generous breathing room, crisp typographic hierarchy, and tactile photography over decorative chrome.

## Colors

The palette preserves the three Heritage Motors brand colors verbatim: **Warm Paper** (`#f6f1e9`) as the primary canvas, **Ink** (`#1c1915`) for primary typography and dark editorial bands, and **Rust** (`#9c4a1f`) as the signature interactive accent for active navigation states, primary calls to action, and key highlights.

- **Brand & Surface:** `warm-paper` (`#f6f1e9`) grounds the reading experience; stepped container tones (`surface-container-low`, `surface-container`) separate cards and detail panels without heavy borders.
- **Ink & Contrast:** `ink` (`#1c1915`) and `on-surface-variant` (`#4A4641`) ensure effortless legibility on paper. Dark cinematic hero sections use `hero-surface` (`#1E1B17`) paired with `on-hero-surface` (`#f6f1e9`).
- **Rust Accent:** `rust` (`#9c4a1f`) carries `on-primary` (`#FFFFFF`) at WCAG AA contrast and is reserved for primary actions, active navigation indicators, and editorial underlines. No neon hues are permitted.

```yaml
colors:
  warm-paper: "#f6f1e9"
  ink: "#1c1915"
  rust: "#9c4a1f"
  primary: "#9c4a1f"
  on-primary: "#FFFFFF"
  primary-container: "#FFDBCC"
  on-primary-container: "#351000"
  surface: "#f6f1e9"
  surface-container-low: "#F5F0E8"
  surface-container: "#E7E2DA"
  surface-container-high: "#E9E1DA"
  on-surface: "#1c1915"
  on-surface-variant: "#4A4641"
  outline: "#7C7670"
  outline-variant: "#CAC6BE"
  hero-surface: "#1E1B17"
  on-hero-surface: "#f6f1e9"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
```

## Typography

Headings use **Gelasio**, a transitional serif engineered with Georgia-like proportions for editorial warmth and authority. Body copy, specifications, and navigation labels use **Proza Libre**, a humanist sans-serif with open counters that remains crisp at small sizes. Technical chassis numbers and tabular figures use **Source Code Pro**.

```yaml
typography:
  display-lg:
    fontFamily: "Gelasio"
    fontSize: 44px
    fontWeight: 600
    lineHeight: 50px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Gelasio"
    fontSize: 32px
    fontWeight: 600
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Gelasio"
    fontSize: 32px
    fontWeight: 600
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Gelasio"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.15px
  headline-sm:
    fontFamily: "Gelasio"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Proza Libre"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Proza Libre"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Proza Libre"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Proza Libre"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0.25px
  label-sm:
    fontFamily: "Proza Libre"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.4px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
```

## Layout & Spacing

Mobile screens use a single-column fluid grid with `16px` horizontal page margins and a `72px` bottom clearance above the fixed five-destination navigation bar. Major editorial sections breathe with `64px` vertical rhythm (`section`) or `32px` compact section gaps, built on an `8px` base grid with `4px` micro-steps.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 64px
  page-margin: 16px
```

## Elevation & Depth

Hierarchy relies on tonal paper layering and hairline `1px` `outline-variant` rules rather than drop shadows. Cards sit on `surface-container-low` against the `surface` canvas with subtle `outline-variant` borders. Only the fixed bottom navigation bar and active overlays use a soft ambient shadow tinted with ink (`#1c1915` at low opacity) to separate from scrolling photography.

## Shapes

Corners are restrained and architectural, echoing printed photographs and machined dash plates. Cards and input fields use `8px` (`DEFAULT`) or `12px` (`md`), buttons use `6px` (`sm`) or pill (`full`) for filter chips, and photography frames keep crisp `8px` corners.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
```

## Motion & Micro-interaction

Motion is unhurried and mechanical. Interactive press and hover states resolve in `150ms`. Car cards support a 4-second CSS slideshow on hover or touch-and-hold (`:active`), crossfading four angles (three exterior, one interior) while honoring `prefers-reduced-motion` by disabling animation and holding the primary angle.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 280ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  slideshow-step:
    duration: 1000ms
    delay: 0ms
    timingFunction: ease-in-out
```

## Voice & Content Strategy

- **Tone of voice:** Knowledgeable, understated, and archival—like a seasoned specialist walking a collector through a private garage. Avoid hype or urgency ("Act now", "Unbelievable").
- **Capitalisation:** Sentence case for headings, buttons, and navigation labels; proper nouns for marques, models, and eras ("1955 Mercedes-Benz 300 SL").
- **Terminology:** Distinguish **Original list price** (historical sticker figure) from the **Sample asking price** shown for each listing.
- **Button labels:** Clear verb phrases ("Start exploring", "Buy now", "Ask a question", "View story").
- **Numbers:** Tabular numerals (`tabular-nums`) for all years, prices, and engine specifications.

## Components

There is no separate `components/` folder and no build step. The canonical component
styles live in `css/style.css`, and the working markup is used directly in the six
pages. Reuse the classes below rather than copying one-off styles:

- **Buttons** — `.btn`, `.btn--primary`, `.btn--secondary`, `.btn--lg`, `.btn--hero`, `.btn--full`, `.btn--icon` (section 6 of the stylesheet).
- **Cards** — `.card`, `.car-card`, `.detail`, `.story-card`, `.stat-card` (sections 6–13).
- **Editorial facts** — `.catalogue-facts` and `.catalogue-fact` for the home-page catalogue summary.
- **Chips and filters** — `.era-chip`, `.era-chip.is-active` / `[aria-current="true"]` (section 9).
- **Typography helpers** — `.type-display`, `.type-headline-lg`, `.type-headline-md`, `.type-headline-sm`, `.type-title-md`, `.type-body-md`, `.type-label-lg`, `.type-label-sm`, `.type-mono-sm` (section 4).
- **Gallery controls** — `.gallery-controls`, `.gallery-btn`, `.gallery-dot`, `.gallery-pause` (section 7).

When adding a component, add its styles to the relevant numbered section of the shared
stylesheet and reuse the existing design tokens.
