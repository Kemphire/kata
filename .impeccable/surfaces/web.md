---
version: 1
slug: "web"
primary_target: "web"
related_targets: []
---

Scope: whole app redesign (replacement world). Mode: Operate.

## Direction contract

THESIS: Ticket booking as a stack of crisp paper tickets — flat panels, hard
edges, nothing floating. The category default it refuses: the generic dark
glassy AI-app chrome this product shipped with before.

OWN-WORLD: Sleek neobrutalism (pinned by the user: shadcn + ekmas/neobrutalism-components).
Warm paper ground (light) / warm near-black (dark), white panels, 2px black
borders, 2px hard offset shadows, one sage-green accent family carrying every
action, muted pastel category chips (lavender/cyan/yellow/rose), Space Grotesk.
Light/dark toggle on <html> class.

STORY: The visitor scans upcoming events by month, filters by name/category/
price, books tickets in two clicks, and manages or cancels bookings; admins
run the catalog. Unpressable actions stay visible as disabled buttons labelled
with the reason (Started / Sold out / Cancelled).

FIRST VIEWPORT: Sidebar shell (desktop) / sticky top bar (mobile) with wordmark
block, nav pills (active = green fill + hard shadow), identity + theme toggle;
content column with page heading and the filter card, then month-grouped
ticket rows with the green Book action at the right.

FORM: seed: none (pinned) — direction pinned whole by the user's words:
"i want Neobrutalism layout", "use shadcn and below shadcn library
(ekmas/neobrutalism-components)", light/dark switch, sidebar desktop/topbar
mobile, Space Grotesk, "sleek not pain in eyes".

FINISH: "unreviewed and undocumented is unfinished; this build ends with the
finish review, the verdict, DESIGN.md, and every shipping raster carrying its
provenance"
