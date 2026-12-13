# Design System: Kata

---
name: Kata
description: Event ticket booking, dressed as a stack of crisp paper tickets — flat panels, hard edges, nothing floating.
world: sleek neobrutalism (shadcn patterns + ekmas/neobrutalism-components vocabulary)
pinnedBy: user — "i want Neobrutalism layout", "use shadcn and below shadcn library", "sleek not pain in eyes"
colors:
  background: "oklch(0.945 0.007 90)"
  secondary-background: "oklch(1 0 0)"
  foreground: "oklch(0.21 0.01 90)"
  muted-foreground: "oklch(0.45 0.012 90)"
  main: "oklch(0.74 0.09 152)"
  main-strong: "oklch(0.68 0.1 152)"
  main-foreground: "oklch(0.22 0.03 152)"
  danger: "oklch(0.72 0.13 25)"
  danger-strong: "oklch(0.64 0.14 25)"
  danger-foreground: "oklch(0.3 0.09 25)"
  danger-ink: "oklch(0.3 0.09 25)"
  danger-soft: "oklch(0.9 0.045 25)"
  border: "oklch(0.24 0.01 90)"
  ring: "oklch(0.24 0.01 90)"
  overlay: "oklch(0.21 0.01 90 / 0.55)"
  chips:
    concert: "oklch(0.9 0.045 300) / oklch(0.3 0.05 300)"
    conference: "oklch(0.9 0.04 210) / oklch(0.3 0.045 210)"
    sports: "oklch(0.91 0.06 100) / oklch(0.32 0.05 100)"
    theatre: "oklch(0.89 0.045 15) / oklch(0.32 0.06 15)"
colors-dark:
  background: "oklch(0.17 0.008 90)"
  secondary-background: "oklch(0.23 0.01 90)"
  foreground: "oklch(0.92 0.008 90)"
  muted-foreground: "oklch(0.68 0.01 90)"
  main: "oklch(0.68 0.09 152)"
  main-strong: "oklch(0.74 0.09 152)"
  main-foreground: "oklch(0.18 0.03 152)"
  danger: "oklch(0.68 0.13 25)"
  danger-strong: "oklch(0.74 0.12 25)"
  danger-foreground: "oklch(0.84 0.085 25)"
  danger-ink: "oklch(0.2 0.06 25)"
  danger-soft: "oklch(0.32 0.06 25)"
  border: "oklch(0.84 0.008 90)"
  ring: "oklch(0.84 0.008 90)"
  overlay: "oklch(0.1 0.005 90 / 0.65)"
  chips: "deep tints of the same four hues with light ink (see styles.css .dark .chip-*)"
typography:
  family: '"Space Grotesk", ui-sans-serif, system-ui, sans-serif'
  display:
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  body:
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  labelVoice:
    fontSize: "0.6875rem"
    fontWeight: 500
    textTransform: uppercase
    letterSpacing: "0.08em"
spacing:
  pageTop: "1.5rem (pt-6)"
  sectionGap: "1.25rem (mt-5)"
  headingGap: "more space above a heading than below"
radius:
  base: "6px (var(--border-radius))"
shadows:
  shadow: "2px 2px 0px 0px var(--border)"
  press: "hover translates by (2px, 2px) and removes the shadow"
borders:
  weight: "2px everywhere (panels, buttons, inputs, chips, date column, dividers within panels: divide-y-2)"
motion:
  riseIn: "0.32s ease-out, opacity + 8px translateY, on page sections"
  dialogIn: "0.2s ease-out on dialog panel"
  fade: "0.15s on scrim"
  reducedMotion: "all three disabled under prefers-reduced-motion"
components:
  - name: Button
    variants: [primary, secondary, ghost, danger, danger-solid]
    spec: "2px border, hard shadow on filled variants, hover press-in, disabled opacity-50 + pointer-events-none, focus ring-2 ring-ring offset-2; sizes sm h-9 / md h-10 / lg h-11"
    file: frontend/src/components/ui/button.tsx
  - name: IconButton
    spec: "32px square, transparent border that gains border-color on hover; danger variant tints toward the danger family"
    file: frontend/src/components/ui/icon-button.tsx
  - name: Badge
    variants: [tint, muted, outline, danger]
    spec: "2px border, squared, 2px vertical padding, tabular where numeric"
    file: frontend/src/components/ui/misc.tsx
  - name: CategoryChip
    spec: "fixed pastel fill per category, dark ink, 2px border, label-voice; deep-tint inverse in dark"
    file: frontend/src/components/event-row.tsx
  - name: TextInput
    spec: "h-10, 2px border, white panel fill, focus ring; invalid = danger border + ring"
    file: frontend/src/components/ui/input.tsx
  - name: Select
    spec: "native select, appearance-none, chevron overlay; width classes belong to the wrapper"
    file: frontend/src/components/ui/input.tsx
  - name: Field
    spec: "label + control + error (danger) or hint (muted)"
    file: frontend/src/components/ui/input.tsx
  - name: Dialog
    spec: "Base UI primitives (focus trap, scroll lock, Escape); panel = white fill, 2px border, hard shadow; scrim = --overlay flat; close IconButton top-right"
    file: frontend/src/components/ui/dialog.tsx
  - name: Stepper
    spec: "bordered 3-part control (minus / numeric input / plus); buttons disable at bounds — never hidden"
    file: frontend/src/components/ui/misc.tsx
  - name: Skeleton
    spec: "bordered panel pulse, bg-background, no shimmer color"
    file: frontend/src/components/ui/misc.tsx
  - name: Spinner
    spec: "border-current arc, currentColor keyed to surrounding text"
    file: frontend/src/components/ui/feedback.tsx
  - name: EmptyState
    spec: "bordered white panel with hard shadow, centered copy, optional action"
    file: frontend/src/components/ui/feedback.tsx
  - name: ErrorPanel
    spec: "danger-soft fill, danger border, dark danger ink, optional Try again (danger button)"
    file: frontend/src/components/ui/feedback.tsx
rules:
  - "Paper Tickets: flat panel + 2px border + 2px hard shadow; no blur/glass/gradients/floating layers"
  - "One Sage: the 152° green carries every action; red only means destructive"
  - "Disabled Means Disabled: unpressable actions stay visible as disabled buttons labelled with the reason (Started / Sold out / Cancelled) and a title naming why — never a dash or omission"
  - "Ledger: tabular-nums (.tnum) on all lining-up numbers"
  - "Two Grounds: light paper / dark near-black via .dark on <html>; pre-hydration script in index.html reads localStorage['kata-theme'] or system preference"
  - "Ticket quantity caps at the event's seats_remaining (exposed by the events API); the backend still enforces remaining seats at booking time and the dialog surfaces its error"
shell:
  desktop: "fixed 16rem sidebar, border-r-2, white panel; nav pills (active = main fill + shadow via .nav-item[data-status]); identity block bottom"
  mobile: "sticky top bar, border-b-2; same pills in one row; identity actions in the bar"
  file: frontend/src/components/app-shell.tsx
verification:
  tool: "nix-shell (playwright-driver.browsers) + Playwright chromium driving the real app; scratch script /tmp (not committed)"
  captures: ".impeccable/shots/ (light+dark × login, register, events, book dialog, bookings, admin; events mobile dark)"
