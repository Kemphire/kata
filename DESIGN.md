# Design System: Kata

## Overview
**Creative North Star: "The Box Office Ledger"**
Kata looks like a box office that keeps its books in ink: one deep violet shell around a lavender-tinted working desk, numbers set in tabular figures, events read as a timetable rather than a card grid. The interface refuses the generic grey SaaS dashboard — rank, date, and state are carried by column rhythm, weight, and case, with a single violet family doing every accent job in the product.

Visitors land on a calm violet gate (sign-in, registration), then work inside a light workspace framed by a dark violet rail. Category, confirmation, and price never introduce a second color family; state colours appear only where they carry meaning (destructive/cancelled).

**Key Characteristics:**
- Deep violet shell + lavender-tinted light workspace, white cards on hairline violet borders
- One violet accent family; category tints are depth steps of the same hue
- Timetable date columns (day / month / weekday stacked, tabular) as the signature move
- Uppercase small-caps label voice for table heads and meta
- Numbers always in tabular figures

## Colors
A violet family on tinted neutrals; hue stays at ~295 across every role, depth and chroma do the separating.
### Primary
- **Violet Accent** (oklch(0.5 0.19 295)): primary buttons, active nav pill, links-on-shell emphasis, focus rings.
- **Violet Deep** (oklch(0.43 0.17 295)): primary button hover/active.
### Neutral
- **Ink** (oklch(0.27 0.035 295)): primary text on light surfaces.
- **Ink Soft / Ink Mute / Ink Faint** (oklch(0.4/0.5/0.66 · 0.03 295)): secondary text, meta, disabled — all tinted from the same hue, never grey.
- **Canvas** (oklch(0.968 0.013 300)): workspace background.
- **Card White** (#ffffff): cards, dialogs, inputs.
- **Hairline** (oklch(0.905 0.026 300)): card borders, row dividers.
- **Shell 900/800/700** (oklch(0.25/0.31/0.38 · 0.06 296)): the dark violet rail, gate background, on-shell hover fills.
### Semantic (meaning-carrying only)
- **Danger** (oklch(0.52 0.17 22) text, oklch(0.94 0.03 22) tint): cancel/delete actions and their confirmations. Never decoration.

### Named Rules
**The One-Hue Rule.** Every accent, chip, and state tint derives from violet hue 295 — if a UI element needs a second accent family, the element is wrong.
**The Ledger Rule.** Anything that lines up numerically (dates, prices, capacity, totals) sets `font-variant-numeric: tabular-nums`.

## Typography
**Display / Body:** the platform workhorse stack (`ui-sans-serif, system-ui, …`). Character comes from weight steps and tracking, not a display face — an Operate surface stays a tool.
### Hierarchy
- **Page title** (600, 1.5rem, tracking −0.02em): one per workspace page, sits left of a live count.
- **Row title** (600, 0.9375rem, tracking −0.01em): event/booking names inside list rows and table cells.
- **Body** (400–500, 0.8125–0.875rem, line-height 1.5): meta lines, dialog copy.
- **Label** (600, 0.6875rem, uppercase, tracking +0.08em): table column heads, month dividers, meta chips.

## Layout
- Desktop: fixed 16rem violet rail on the left; workspace content in a centered max-w-5xl column (padding 1–1.5rem, top 2.5rem).
- Phone: violet top bar (wordmark + identity + pill nav row); workspace flows beneath, sticky at top.
- Content rhythm: 8px base unit — filter card 0.5rem padding, row padding 0.75–1.25rem, list sections separated by 1.5rem, more space above headings than below.
- Breakpoints: single `lg` (64rem) split between rail and top-bar; dialogs end-anchored (bottom sheet) below `sm`.

## Elevation & Depth
Two-layer soft shadowing; depth is quiet and structural, never glowing.
**Shadow Vocabulary:**
- **Card:** `0 1px 2px oklch(0.27 0.035 295 / 0.06), 0 4px 16px oklch(0.27 0.035 295 / 0.05)` — list cards, primary buttons.
- **Pop:** `0 2px 4px oklch(0.21 0.045 295 / 0.1), 0 12px 40px oklch(0.21 0.045 295 / 0.18)` — dialogs and the gate card only.

## Shapes
- Control radius 8px (buttons, inputs, pills' parents), card radius 12px, full-round for chips and mobile nav pills.
- Hairline 1px borders in **Hairline**; hover borders step to accent-300.
- Lists are single rounded cards divided by hairlines (no nested cards).

## Components
- **Button — primary:** violet-600 ground, white text, card shadow; hover violet-700; disabled at 45% opacity, no pointer. Sizes 32/40/44px.
- **Button — secondary / ghost:** white or transparent ground, violet-800 text, hairline border; hover accent-50 ground.
- **Button — danger-solid:** reserved for confirmed destructive actions; quiet danger-variant (outline) invites, solid confirms.
- **Input / Select:** 40px, card-white ground, hairline border, violet placeholder tint; hover accent-300 border, focus accent-500 border + ring; invalid borders danger.
- **Event / booking row:** timetable date column (tabular day numeral, uppercase month, weekday) | name + category chip + meta | right-aligned price + action. Hairline-divided inside one card.
- **Category chip:** uppercase label voice on accent-100 with a depth-coded violet dot (concert 700, conference 400, sports 300, theatre 900).
- **State badge:** tint (Confirmed), muted (Cancelled), outline (started) — never a second accent.
- **Dialog:** white panel, 12px radius, pop shadow, dimmed violet-black backdrop (45%); header with title + close; portal-mounted, Escape/backdrop to close, focus moved in and restored.
- **Rail / top bar:** violet-900 ground; active item is a violet-600 pill with white text; identity row (avatar initial, name, email, sign-out) pinned at rail bottom.

## Do's and Don'ts
### Do:
**Do** set every aligned number in tabular figures (`tnum`).
**Do** keep category and status color inside the violet family; separate by depth, not hue.
**Do** use the uppercase label voice for column heads and meta (`label-voice`).
**Do** confirm destructive actions with a solid danger button in a dialog.
### Don't:
**Don't** introduce a second accent family or grey-neutral text — tint neutrals from hue 295.
**Don't** use eyebrows/kickers above headings, gradient text, glass blur, or hard offset shadows.
**Don't** ship emoji or unicode glyphs as icons — use the in-repo 1.75px-stroke SVG set.
**Don't** let browser-default scrollbars ship; they are thin and violet-tinted (`scrollbar-color: accent-300`).
