---
version: 1
slug: "frontend-src-routes-admin-events-tsx"
primary_target: "frontend/src/routes/admin/events.tsx"
related_targets: ["frontend/src/routes/login.tsx"]
---

# Surface brief: /admin/events (+ /login)

- Scope: Admin events management surface (web, Operate mode) plus its login gate. Fresh frontend scaffold (TanStack Start, Tailwind 4, shadcn).
- Mode: Operate — scanability, consistency, real admin usage lead.
- Audience: Admins (backend role "admin", wildcard permissions) managing the event catalog.
- Job: Add, update, and remove events; scan the catalog fast.
- Proof: Real API integration against FastAPI /events CRUD + /auth/login; JWT now carries roles.
- Constraints: shadcn components, Tailwind, purple brief. Vite proxy /api → backend (no backend CORS change).
- Direction: Deep violet shell + light workspace.

## Direction contract

- **THESIS:** One disciplined working surface where the event catalog itself is the interface — rank and state carried by column rhythm, weight, and violet reversal; it refuses the generic grey card-grid dashboard.
- **OWN-WORLD:** Deep violet shell (dark oklch violet rail and header) around a lavender-tinted light workspace; a single violet accent family for primary actions, focus, and category tints derived from the same hue; white cards, hairline violet borders; no second accent family.
- **STORY:** An admin signs in on a calm violet gate, lands on Events, reads the whole catalog as one dense table, and adds, edits, or retires an event without leaving the page; a non-admin is refused with a clear explanation and a way back.
- **FIRST VIEWPORT:** Left violet rail (wordmark, nav, signed-in identity at the bottom); workspace header "Events" with live count left and primary "New event" button top right; beneath it a search field and category filter; the table starts in the first viewport with 8+ rows visible.
- **FORM:** Brief-pinned composition: rail + workspace admin shell with timetable column rhythm in the table (tabular figures, dense rows, weight-and-case hierarchy). seed: f99a966e1d4581f9
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
