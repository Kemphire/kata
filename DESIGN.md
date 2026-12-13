# Design System: Kata

<!-- impeccable:design-map -->
Colors: primary: main oklch(0.74 0.09 152); neutral: background oklch(0.945 0.007 90); semantic: danger oklch(0.72 0.13 25); neutral: foreground oklch(0.21 0.01 90)
North Star: "A Stack of Paper Tickets"
Rules:
- The Paper Tickets Rule. Every surface is a flat panel: white fill, 2px border in `--border`, `2px 2px 0` hard offset shadow in the border color. No blur, no glass, no floating layers, no gradients. Depth comes only from the hard shadow, and only on chrome that presses (buttons, cards, dialog, wordmark).
- The One Sage Rule. The ~152° green family carries every action fill (`--main`), the selection, and the nav active state; if an element needs a second accent family for emphasis, it is wrong. Category chips are the one exception: four fixed muted pastels (lavender concert, cyan conference, yellow sports, rose theatre) that never carry actions.
- The Disabled Means Disabled Rule. An action the visitor cannot press stays on screen as a real `disabled` button, labelled with the reason ("Started", "Sold out", "Cancelled") and a `title` naming why. Never remove it or replace it with a dash placeholder. Sold-out state comes from the event's `seats_remaining` (0 = sold out).
- The Ledger Rule. Anything that lines up numerically (dates, prices, capacity, totals) sets `font-variant-numeric: tabular-nums` via `.tnum`.
- The Two Grounds Rule. Light is warm paper (`background` 0.945) with white panels; dark is warm near-black (0.17) with 0.23 panels and light borders (`--border` 0.84). Both switch on the `.dark` class of `<html>`, set pre-hydration from `localStorage["kata-theme"]` or system preference. Nothing else in the system changes between them.
Elevation:
- shadow — `2px 2px 0px 0px var(--border)`: buttons, cards, table containers, wordmark block. Pressed/hover states translate by the shadow offset and drop the shadow (`hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none`).
- pop — dialog panel: same 2px border + hard shadow over the `--overlay` scrim; scrim darkens only (0.55 alpha), never blurs.
- none — rows inside a panel, inputs, nav pills at rest: border only, no shadow.
Don't:
- Don't use backdrop-filter, blur, glass, or gradient decoration anywhere.
- Don't introduce a second accent hue for actions; red is reserved for destructive meaning.
- Don't replace an unpressable button with text, a dash, or omission.
- Don't make borders thicker than 2px or shadows deeper than 2px — sleek, not slabby.
- Don't uppercase body copy; uppercase stays in `.label-voice` (table heads, meta) only.
Do:
- Do keep focus rings as 2px `ring-ring` (border color) with 2px offset on every interactive element.
- Do set `text-danger-foreground` for danger text on panels and `text-danger-ink` only on solid danger fills.
- Do use `.tnum` on any number column and `.label-voice` for small section labels.
- Do let Space Grotesk carry headings at weight 600 and body at 400 — geometry, not shout.
Components (12): Button (primary/secondary/ghost/danger/danger-solid), IconButton, Badge (tint/muted/outline/danger), TextInput, Select (native), Field, Dialog + DialogHeader (Base UI), Stepper, Skeleton, Spinner, EmptyState, ErrorPanel
Full: .impeccable/design-full.md (read a section when you need its detail)
