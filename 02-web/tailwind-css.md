---
tags: [web, css, tailwind]
---

# Tailwind CSS

Used for styling on **every** web project regardless of framework.

## Conventions

- **Tailwind CSS v4**, configured in CSS with `@theme` — no `tailwind.config.js`.
- Style with utility classes in markup. Extract a component/partial when the same utility combination repeats across multiple places (DRY — see [engineering-principles](../00-global/engineering-principles.md)), rather than writing custom CSS classes to "clean up" markup.
- Use the `@theme` block (colors, spacing, font sizes) as the single source of design tokens.
- **No arbitrary-value utilities** (`w-[323px]`, `text-[#1a2b3c]`, `mt-[17px]`) to sidestep the theme — add missing values to `@theme` first, then use the token. The only exception is matching the exact pixel dimensions of a third-party asset.
- Use `@apply` only for a repeated utility cluster that can't be extracted into a framework component.
- Keep `@theme` DRY: shared design tokens defined once.

## Responsiveness

Builds on [responsive-design](../00-global/responsive-design.md):

- Mobile-first ordering: unprefixed utilities = smallest viewport, then `sm:`/`md:`/`lg:`/`xl:`/`2xl:` override for larger ones — never desktop-first.
- Minimum verification set: **~375px** (mobile), **~768px** (tablet), **~1280px+** (desktop). A layout that only works at one of these isn't finished.
- No fixed pixel widths/heights on layout containers — use `flex`/`grid` with relative sizing, `max-w-*`/`min-w-0`. Always constrain media (`max-w-full h-auto` or `aspect-*`).

## Color tokens

- Never use Tailwind's raw palette (`blue-500`, `red-600`, `white`, `black`) or ad-hoc hex values directly in markup/components. Every color goes through a **semantic token** — `primary`, `secondary`, `accent`, `success`, `warning`, `danger`, `background`, `surface`, `text`, `text-muted`, `border`, `on-primary`, `on-danger`, `overlay`, etc. (`bg-primary`, `text-danger`).
- Define each semantic token once, in the `@theme` block of the global stylesheet (`--color-primary: ...`). Dark mode or white-labeling overrides those same variables in that stylesheet, never in a second set of tokens.
- Name by **role**, not hue: `primary`/`danger`, never `blue`/`red` — rebranding, white-labeling, or dark mode then becomes a single-file token change, never a find-and-replace across components.
