import { createFileRoute, redirect } from "@tanstack/react-router";
import { useCallback, useEffect, useMemo, useState } from "react";
import { AppShell } from "#/components/app-shell";
import { EventRow } from "#/components/event-row";
import { SearchIcon } from "#/components/icons";
import {
	Button,
	EmptyState,
	ErrorPanel,
	Select,
	TextInput,
} from "#/components/ui";
import { getSessionSnapshot } from "#/lib/auth";
import { searchEvents } from "#/lib/events";
import { formatMonthYear } from "#/lib/format";
import { EVENT_CATEGORIES, type Event, type EventCategory } from "#/lib/types";

export const Route = createFileRoute("/")({
	beforeLoad: ({ location }) => {
		if (!getSessionSnapshot()) {
			throw redirect({
				to: "/login",
				search: { redirect: location.pathname },
			});
		}
	},
	component: Dashboard,
});

const CATEGORY_OPTIONS: Array<
	{ value: ""; label: string } | { value: EventCategory; label: string }
> = [
	{ value: "", label: "All categories" },
	...EVENT_CATEGORIES.map((value) => ({
		value,
		label: value.charAt(0).toUpperCase() + value.slice(1),
	})),
];

function Dashboard() {
	const [nameInput, setNameInput] = useState("");
	const [name, setName] = useState("");
	const [category, setCategory] = useState<"" | EventCategory>("");
	const [minPrice, setMinPrice] = useState("");
	const [maxPrice, setMaxPrice] = useState("");

	const [events, setEvents] = useState<Event[] | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [loading, setLoading] = useState(true);

	// Debounce the free-text search so typing doesn't fire a request per key.
	useEffect(() => {
		const timer = setTimeout(() => setName(nameInput.trim()), 250);
		return () => clearTimeout(timer);
	}, [nameInput]);

	const load = useCallback(
		async (signal?: AbortSignal) => {
			setLoading(true);
			try {
				const data = await searchEvents(
					{ name, category, minPrice, maxPrice, upcomingOnly: true },
					signal,
				);
				setEvents(data);
				setError(null);
			} catch (cause) {
				if (signal?.aborted) return;
				setError(
					cause instanceof Error
						? cause.message
						: "Couldn't load events. Please try again.",
				);
			} finally {
				if (!signal?.aborted) setLoading(false);
			}
		},
		[name, category, minPrice, maxPrice],
	);

	useEffect(() => {
		const controller = new AbortController();
		load(controller.signal);
		return () => controller.abort();
	}, [load]);

	const filtersActive = Boolean(name || category || minPrice || maxPrice);

	const clearFilters = () => {
		setNameInput("");
		setName("");
		setCategory("");
		setMinPrice("");
		setMaxPrice("");
	};

	const groups = useMemo(() => {
		const byMonth = new Map<string, Event[]>();
		for (const event of events ?? []) {
			const key = formatMonthYear(event.starts_at);
			const bucket = byMonth.get(key);
			if (bucket) bucket.push(event);
			else byMonth.set(key, [event]);
		}
		return [...byMonth.entries()];
	}, [events]);

	return (
		<AppShell>
			<header className="rise-in flex flex-wrap items-baseline justify-between gap-2">
				<h1 className="text-2xl font-semibold tracking-[-0.02em] text-ink">
					Upcoming events
				</h1>
				<p className="tnum text-sm text-ink-mute">
					{loading ? "Loading…" : `${events?.length ?? 0} upcoming`}
				</p>
			</header>

			<search className="rise-in mt-5 flex flex-wrap items-center gap-2 rounded-xl border border-line bg-card p-2 shadow-[var(--shadow-card)]">
				<div className="relative min-w-52 flex-1">
					<SearchIcon className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-faint" />
					<TextInput
						aria-label="Search events by name"
						placeholder="Search events"
						value={nameInput}
						onChange={(e) => setNameInput(e.target.value)}
						className="pl-9"
					/>
				</div>
				<Select
					aria-label="Filter by category"
					value={category}
					onChange={(e) => setCategory(e.target.value as "" | EventCategory)}
					className="w-40"
				>
					{CATEGORY_OPTIONS.map((option) => (
						<option key={option.value} value={option.value}>
							{option.label}
						</option>
					))}
				</Select>
				<div className="flex items-center gap-2">
					<TextInput
						aria-label="Minimum price"
						type="number"
						min="0"
						placeholder="Min $"
						value={minPrice}
						onChange={(e) => setMinPrice(e.target.value)}
						className="w-24"
					/>
					<span aria-hidden className="text-ink-faint">
						–
					</span>
					<TextInput
						aria-label="Maximum price"
						type="number"
						min="0"
						placeholder="Max $"
						value={maxPrice}
						onChange={(e) => setMaxPrice(e.target.value)}
						className="w-24"
					/>
				</div>
				{filtersActive ? (
					<Button variant="ghost" size="sm" onClick={clearFilters}>
						Clear
					</Button>
				) : null}
			</search>

			{error ? (
				<div className="mt-5">
					<ErrorPanel message={error} onRetry={() => load()} />
				</div>
			) : null}

			{loading ? (
				<div className="mt-5 flex flex-col gap-3" aria-hidden>
					{[0, 1, 2, 3].map((i) => (
						<div
							key={i}
							className="flex h-16 animate-pulse rounded-xl border border-line bg-card px-5"
						>
							<div className="my-auto h-8 w-10 rounded bg-canvas-deep" />
							<div className="my-auto ml-5 h-3 w-1/3 rounded bg-canvas-deep" />
						</div>
					))}
				</div>
			) : events && events.length > 0 ? (
				<div className="mt-5 flex flex-col gap-6">
					{groups.map(([month, monthEvents]) => (
						<section key={month}>
							<h2 className="label-voice mb-2 px-1 text-ink-faint">
								{month} · {monthEvents.length}{" "}
								{monthEvents.length === 1 ? "event" : "events"}
							</h2>
							<ul className="divide-y divide-line overflow-hidden rounded-xl border border-line bg-card shadow-[var(--shadow-card)]">
								{monthEvents.map((event) => (
									<EventRow key={event.id} event={event} />
								))}
							</ul>
						</section>
					))}
				</div>
			) : (
				<div className="mt-5">
					<EmptyState
						title="No upcoming events"
						detail={
							filtersActive
								? "Nothing matches these filters. Try widening your search."
								: "There are no upcoming events yet. Check back soon."
						}
						action={
							filtersActive ? (
								<Button variant="secondary" onClick={clearFilters}>
									Clear filters
								</Button>
							) : undefined
						}
					/>
				</div>
			)}
		</AppShell>
	);
}
