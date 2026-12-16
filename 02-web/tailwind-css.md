---
tags: [web, css, tailwind]
---

# Tailwind CSS

Used for styling on **every** web project regardless of framework — see [tech-stack-map](../00-global/tech-stack-map.md).

## Conventions

- Utility classes in markup are the default. Extract a component/partial when the same utility combination repeats across multiple places (DRY — see [engineering-principles](../00-global/engineering-principles.md)), rather than writing custom CSS classes to "clean up" markup.
- Use Tailwind's `theme` config (colors, spacing, font sizes) as the single source of design tokens.
- **No arbitrary-value utilities** (`w-[323px]`, `text-[#1a2b3c]`, `mt-[17px]`) to sidestep the theme — add missing values to `theme.extend` / `@theme` first, then use the token. Arbitrary values are acceptable only for genuinely one-off cases (e.g. matching an exact third-party asset's pixel dimensions), never for anything that could repeat.
- Use `@apply` sparingly, only for truly repeated, non-componentizable utility clusters — prefer extracting a framework component first.
- Keep the Tailwind config DRY: shared design tokens defined once, not duplicated across projects unless a project genuinely has its own brand.

## Responsiveness

Builds on [responsive-design](../00-global/responsive-design.md):

- Mobile-first ordering: unprefixed utilities = smallest viewport, then `sm:`/`md:`/`lg:`/`xl:`/`2xl:` override for larger ones — never desktop-first.
- Minimum verification set: **~375px** (mobile), **~768px** (tablet), **~1280px+** (desktop). A layout that only works at one of these isn't finished.
- No fixed pixel widths/heights on layout containers — use `flex`/`grid` with relative sizing, `max-w-*`/`min-w-0`. Always constrain media (`max-w-full h-auto` or `aspect-*`).

## Color tokens

- Never use Tailwind's raw palette (`blue-500`, `red-600`, `white`, `black`) or ad-hoc hex values directly in markup/components. Every color goes through a **semantic token** — `primary`, `secondary`, `accent`, `success`, `warning`, `danger`, `background`, `surface`, `text`, `text-muted`, `border`, `on-primary`, `on-danger`, `overlay`, etc. (`bg-primary`, `text-danger`).
- Define semantic tokens once as **CSS custom properties** (e.g. `:root` in the global stylesheet) and wire them into Tailwind's theme (`@theme` in Tailwind v4 / `theme.extend.colors`).
- Name by **role**, not hue: `primary`/`danger`, never `blue`/`red` — rebranding, white-labeling, or dark mode then becomes a single-file token change, never a find-and-replace across components.
