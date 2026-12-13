import { createFileRoute, redirect } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { AppShell } from "#/components/app-shell";
import { EventRow } from "#/components/event-row";
import { SearchIcon } from "#/components/icons";
import { Button } from "#/components/ui/button";
import { EmptyState, ErrorPanel } from "#/components/ui/feedback";
import { Select, TextInput } from "#/components/ui/input";
import { Skeleton } from "#/components/ui/misc";
import { getSessionSnapshot } from "#/lib/auth";
import { formatMonthYear } from "#/lib/format";
import { useEventsSearch } from "#/lib/queries";
import {
	EVENT_CATEGORIES,
	type Event,
	type EventCategory,
} from "#/lib/schemas";
import { useDebouncedValue } from "#/lib/use-debounced-value";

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

/**
 * Dashboard: filter state is UI state, results are query state — the
 * component only wires them together and renders.
 */
function Dashboard() {
	const [nameInput, setNameInput] = useState("");
	const [category, setCategory] = useState<"" | EventCategory>("");
	const [minPrice, setMinPrice] = useState("");
	const [maxPrice, setMaxPrice] = useState("");

	// Debounce the free-text search so typing doesn't fire a request per key.
	const name = useDebouncedValue(nameInput.trim(), 250);

	const {
		data: events,
		isPending,
		error,
		refetch,
	} = useEventsSearch({
		name,
		category,
		minPrice,
		maxPrice,
		upcomingOnly: true,
	});

	const filtersActive = Boolean(nameInput || category || minPrice || maxPrice);

	const clearFilters = () => {
		setNameInput("");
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
				<h1 className="text-2xl">Upcoming events</h1>
				<p className="tnum text-sm text-muted-foreground">
					{isPending ? "Loading…" : `${events?.length ?? 0} upcoming`}
				</p>
			</header>

			<search className="rise-in mt-5 flex flex-wrap items-center gap-2 rounded-base border-2 border-border bg-secondary-background p-2 shadow-shadow">
				<div className="relative min-w-52 flex-1">
					<SearchIcon className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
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
					<span aria-hidden className="text-muted-foreground">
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
					<ErrorPanel message={error.message} onRetry={() => refetch()} />
				</div>
			) : null}

			{isPending ? (
				<div className="mt-5 flex flex-col gap-3" aria-hidden>
					{[0, 1, 2, 3].map((i) => (
						<Skeleton key={i} className="h-16" />
					))}
				</div>
			) : events && events.length > 0 ? (
				<div className="mt-4 flex flex-col gap-5">
					{groups.map(([month, monthEvents]) => (
						<section key={month}>
							<h2 className="label-voice mb-2 px-1 text-muted-foreground">
								{month} · {monthEvents.length}{" "}
								{monthEvents.length === 1 ? "event" : "events"}
							</h2>
							<ul className="divide-y-2 divide-border overflow-hidden rounded-base border-2 border-border bg-secondary-background shadow-shadow">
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
