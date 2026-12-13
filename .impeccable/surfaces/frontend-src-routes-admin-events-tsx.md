---
version: 1
slug: "frontend-src-routes-admin-events-tsx"
primary_target: "frontend/src/routes/admin/events.tsx"
related_targets: ["frontend/src/routes/login.tsx"]
---

---
version: 1
slug: "frontend-src-routes-admin-events-tsx"
primary_target: "frontend/src/routes/admin/events.tsx"
related_targets: ["frontend/src/routes/login.tsx"]
---

# Surface brief: /admin/events (+ /login)

- Scope: App-wide theme overhaul anchored on the admin events surface (web, Operate mode) plus its login gate; all routes share the token system in `frontend/src/styles.css`.
- Mode: Operate — scanability, consistency, real admin usage lead.
- Audience: Admins (backend role "admin", wildcard permissions) managing the event catalog; end users browsing and booking events in the evening.
- Job: Add, update, and remove events; scan the catalog fast.
- Proof: Real API integration against FastAPI /events CRUD + /auth/login; JWT now carries roles.
- Constraints: TanStack Start + Tailwind 4, Vite proxy /api → backend. User pinned "vintage polished" + "sleek liquid glass"; free to restructure; glass belongs on shell + overlays; evening personal scene. Replaces the deep-violet world.

## Direction contract

- **THESIS:** The booking app as the saloon of a great liner at night — one warm dark room where polished chrome frames glowing glass; it refuses both the neon-gradient dark dashboard and the sterile white admin table.
- **OWN-WORLD:** Black-bronze lacquer ground with champagne ambient pools; chrome hairlines as the only structure; one champagne-gold accent family; engraved Roman caps (Marcellus) for display, a geometric sans (Jost) as the working voice; liquid glass reserved for the chrome — rail, top bar, dialogs — as solved translucent panes with chrome trim; content panels stay crisp lacquer. RAISES: solved glass-material spec (donor: acetate tab board), registration-grade hairline discipline (donor: design annual plates), the booking dialog owns the viewport as the one full-commitment glass moment (donor: vertical feed).
- **STORY:** A guest signs in at a glass gate, browses the evening's program as a lacquered programme of events, books through a glass pane that owns the screen for a moment, and finds every ticket in their ledger; the admin reads the catalog as a dense engraved manifest.
- **FIRST VIEWPORT:** Glass rail left (KATA plaque, nav, signed-in identity at the bottom); workspace header in engraved caps with live count left and the primary action top right; beneath it search and filters; the list or table starts in the first viewport with 8+ rows visible.
- **FORM:** Assigned direction, position 5 of the grounded list. seed: e5db427d4919bf12
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
