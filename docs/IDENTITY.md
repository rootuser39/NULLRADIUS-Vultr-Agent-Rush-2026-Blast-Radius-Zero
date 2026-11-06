# INVARIANT / design system

**Parent identity:** INVARIANT  
**Project 001:** NULLRADIUS  
**Principle:** Control is a property, not a promise.

The identity uses matte obsidian, cold metallic silver and very restrained crimson. The experience is engineering-first: clear hierarchy, hairline dividers, precision spacing and legible states, not simulated claims of operational capability.

## Visual tokens

| Role | Hex |
|---|---|
| Obsidian | `#08090B` |
| Raised surface | `#111317` |
| Graphite divider | `#2A2E35` |
| Primary type | `#E7E9ED` |
| Cold silver | `#C8D0D9` |
| Muted steel | `#959DA9` |
| Brand crimson | `#A33444` |
| Allowed / positive | `#A8BDB8` |
| Denied / negative | `#D88388` |

## Design assets

- `assets/invariant-cover.svg` — vector adaptation of the 1920 × 720 INVARIANT banner for GitHub display.
- `assets/mark.svg` and `ui/assets/mark.svg` — emblem for documentation, favicon and execution field.
- `ui/identity.css` — visual theme layered over the stable `ui/style.css` layout.
- Original PNG cover and emblem masters were created separately. The repository currently holds the equivalent native SVG brand artwork, not the original raster PNG files.

## Engineering rules

1. Keep keyboard focus clearly visible and respect `prefers-reduced-motion`.
2. Label code source accurately: rehearsal uses fixed code in real containers; live mode calls Vultr. Never invent backend events.
3. Make allowable versus denied actions distinguishable by labels and text, not only color.
4. Prefer spacing and hierarchy over visual noise; no glowing abstract brains, fake telemetry, or inflated claims.
5. Maintain the INVARIANT parent / NULLRADIUS product distinction across docs and UI.

## Local check

```bash
python3 -m http.server 8080 --bind 127.0.0.1 --directory ui
```

Visit http://127.0.0.1:8080. Confirm the console, architecture and evidence navigation, scenario replays, export, and animation pause.

## Motion identity

The README hero is a self-contained **SMIL-animated SVG** with a crisp vector static frame: a slow ring tracer (12 seconds), subdued wordmark light pass (13 seconds), restrained base-line signal (16 seconds) and tiny node pulse (6 seconds). It uses no scripts, external font loads or remote assets.

A separate `assets/invariant-cover-static.svg` retains the exact prior design and is selected via the README `<picture>` media query when visitors prefer reduced motion. GitHub rendering and animation support can vary by view/browser; inspect the rendered README rather than assuming the GitHub file viewer will animate SVGs.

The console uses tiny CSS animations on the stationary brand mark, header wordmark and core emblem. The existing **Pause motion** button now pauses these CSS animations as well as the canvas, while the OS reduced-motion preference disables them.

