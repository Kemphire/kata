# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

People using the product day-to-day: they log in and manage their own work, records, or tasks. No further audience detail confirmed yet.

## Product Purpose

An event ticket-booking platform. Users discover upcoming events, search and filter them, book tickets (choosing quantity), and manage their bookings (cancelling where allowed). Admins manage events (create, update, delete) and add seats. Success: a visually appealing, responsive app with a great user experience across all flows.

## Positioning

Undecided — not a current concern; the product is a role-based event booking application.

## Operating Context

Web app used day-to-day; users log in to book and manage tickets. Backend is a FastAPI service with JWT auth and Postgres.

## Capabilities and Constraints

- Confirmed stack (existing codebase): TanStack Start (React 19, TanStack Router, Tailwind CSS 4, Vite, Biome) frontend in `frontend/`; FastAPI (Python 3.14, SQLAlchemy async, asyncpg, JWT auth via pyjwt + pwdlib, Alembic, Postgres 19) backend in `backend/`; Docker Compose for db + backend.
- Features (confirmed scope): user registration and login forms; dashboard/homepage listing all upcoming events; event search and filtering; a "Book" button per event with quantity choice, disabled when the event is sold out or has already started; a "My Bookings" page with a Cancel button on cancellable bookings; admin UI to add, update, and delete events and add seats.
- Roles: regular users and admin users (role-based access).
- Design ambition: visually appealing, responsive, great user experience.
- Frontend integrates with the real backend (no mocks).

## Brand Commitments

None confirmed.

## Evidence on Hand

- Working FastAPI backend with auth scaffolding (`backend/src/api/`).
- Runnable frontend scaffold (`frontend/`, `npm run dev`, port 3000).
- No real content, data, demos, or assets yet.

## Product Principles

None yet — depends on the product definition.

## Accessibility & Inclusion

No established standard yet.
