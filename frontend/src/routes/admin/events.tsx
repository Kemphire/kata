import { createFileRoute } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { AddSeatsDialog } from "#/components/admin/add-seats-dialog";
import { DeleteEventDialog } from "#/components/admin/delete-event-dialog";
import { EventFormDialog } from "#/components/admin/event-form-dialog";
import { CategoryChip } from "#/components/event-row";
import {
	PencilIcon,
	PlusIcon,
	SearchIcon,
	SquarePlusIcon,
	TrashIcon,
} from "#/components/icons";
import { Button } from "#/components/ui/button";
import { EmptyState, ErrorPanel } from "#/components/ui/feedback";
import { IconButton } from "#/components/ui/icon-button";
import { Select, TextInput } from "#/components/ui/input";
import { Skeleton } from "#/components/ui/misc";
import {
	formatEventDate,
	formatEventTime,
	formatPrice,
	isPast,
} from "#/lib/format";
import { useEventsSearch } from "#/lib/queries";
import {
	EVENT_CATEGORIES,
	type Event,
	type EventCategory,
} from "#/lib/schemas";
import { useDebouncedValue } from "#/lib/use-debounced-value";

export const Route = createFileRoute("/admin/events")({
	component: AdminEvents,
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
 * Admin catalog: search state + dialog state are the only local states;
 * data lives in the query, and mutations refresh it via invalidation.
 */
function AdminEvents() {
	const [nameInput, setNameInput] = useState("");
	const [category, setCategory] = useState<"" | EventCategory>("");

	const [formEvent, setFormEvent] = useState<Event | "new" | null>(null);
	const [seatsEvent, setSeatsEvent] = useState<Event | null>(null);
	const [deleteTarget, setDeleteTarget] = useState<Event | null>(null);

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
		// Admin catalog: no upcoming filter, past events stay manageable.
		upcomingOnly: false,
	});

	const sorted = useMemo(
		() =>
			[...(events ?? [])].sort(
				(a, b) =>
					new Date(a.starts_at).getTime() - new Date(b.starts_at).getTime(),
			),
		[events],
	);

	const filtersActive = Boolean(nameInput || category);

	const clearFilters = () => {
		setNameInput("");
		setCategory("");
	};

	return (
		<>
			<header className="rise-in flex flex-wrap items-center justify-between gap-3">
				<div className="flex items-baseline gap-3">
					<h1 className="text-2xl">Events</h1>
					<span className="tnum text-sm text-muted-foreground">
						{isPending ? "Loading…" : `${sorted.length} in catalog`}
					</span>
				</div>
				<Button onClick={() => setFormEvent("new")}>
					<PlusIcon className="size-4" />
					New event
				</Button>
			</header>

			<search className="rise-in mt-5 flex flex-wrap items-center gap-2 rounded-base border-2 border-border bg-secondary-background p-2 shadow-shadow">
				<div className="relative min-w-52 flex-1">
					<SearchIcon className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
					<TextInput
						aria-label="Search events by name"
						placeholder="Search catalog"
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
				<div className="mt-5 flex flex-col gap-2" aria-hidden>
					{[0, 1, 2, 3, 4].map((i) => (
						<Skeleton key={i} className="h-12" />
					))}
				</div>
			) : sorted.length === 0 ? (
				<div className="mt-5">
					<EmptyState
						title={filtersActive ? "No events match" : "No events yet"}
						detail={
							filtersActive
								? "Nothing in the catalog matches these filters."
								: "Create your first event to open the box office."
						}
						action={
							filtersActive ? undefined : (
								<Button onClick={() => setFormEvent("new")}>
									<PlusIcon className="size-4" />
									New event
								</Button>
							)
						}
					/>
				</div>
			) : (
				<div className="mt-5 overflow-hidden rounded-base border-2 border-border bg-secondary-background shadow-shadow">
					<div className="overflow-x-auto">
						<table className="w-full min-w-[860px] text-sm">
							<thead>
								<tr className="border-b-2 border-border bg-background">
									<th className="label-voice px-4 py-3 text-left text-muted-foreground">
										Code
									</th>
									<th className="label-voice px-4 py-3 text-left text-muted-foreground">
										Event
									</th>
									<th className="label-voice px-4 py-3 text-left text-muted-foreground">
										Category
									</th>
									<th className="label-voice px-4 py-3 text-left text-muted-foreground">
										Starts
									</th>
									<th className="label-voice px-4 py-3 text-right text-muted-foreground">
										Price
									</th>
									<th className="label-voice px-4 py-3 text-right text-muted-foreground">
										Left
									</th>
									<th className="label-voice px-4 py-3 text-right text-muted-foreground">
										Capacity
									</th>
									<th className="relative px-4 py-3">
										<span className="sr-only">Actions</span>
									</th>
								</tr>
							</thead>
							<tbody className="divide-y-2 divide-border">
								{sorted.map((event) => (
									<EventTableRow
										key={event.id}
										event={event}
										onEdit={() => setFormEvent(event)}
										onSeats={() => setSeatsEvent(event)}
										onDelete={() => setDeleteTarget(event)}
									/>
								))}
							</tbody>
						</table>
					</div>
				</div>
			)}

			{formEvent !== null ? (
				<EventFormDialog
					event={formEvent === "new" ? null : formEvent}
					onClose={() => setFormEvent(null)}
				/>
			) : null}
			{seatsEvent ? (
				<AddSeatsDialog
					event={seatsEvent}
					onClose={() => setSeatsEvent(null)}
				/>
			) : null}
			{deleteTarget ? (
				<DeleteEventDialog
					event={deleteTarget}
					onClose={() => setDeleteTarget(null)}
				/>
			) : null}
		</>
	);
}

function EventTableRow({
	event,
	onEdit,
	onSeats,
	onDelete,
}: {
	event: Event;
	onEdit: () => void;
	onSeats: () => void;
	onDelete: () => void;
}) {
	const started = isPast(event.starts_at);
	return (
		<tr className="group transition-colors hover:bg-background">
			<td className="tnum px-4 py-3 align-top font-medium text-muted-foreground">
				{event.event_code}
			</td>
			<td className="px-4 py-3 align-top">
				<p className="font-medium">{event.name}</p>
				<p className="text-[13px] text-muted-foreground">{event.venue}</p>
			</td>
			<td className="px-4 py-3 align-top">
				<CategoryChip category={event.category} />
			</td>
			<td className="tnum px-4 py-3 align-top">
				{formatEventDate(event.starts_at)}
				<span className="block text-[13px] text-muted-foreground">
					{formatEventTime(event.starts_at)}
					{started ? " · started" : ""}
				</span>
			</td>
			<td className="tnum px-4 py-3 text-right align-top">
				{formatPrice(event.ticket_price)}
			</td>
			<td className="tnum px-4 py-3 text-right align-top">
				<span
					className={
						event.seats_remaining !== null && event.seats_remaining <= 0
							? "text-danger-foreground"
							: ""
					}
				>
					{event.seats_remaining ?? "—"}
				</span>
			</td>
			<td className="tnum px-4 py-3 text-right align-top">{event.capacity}</td>
			<td className="px-4 py-2 align-top">
				<div className="flex items-center justify-end gap-1">
					<IconButton label={`Edit ${event.name}`} onClick={onEdit}>
						<PencilIcon />
					</IconButton>
					<IconButton label={`Add seats to ${event.name}`} onClick={onSeats}>
						<SquarePlusIcon />
					</IconButton>
					<IconButton
						label={`Delete ${event.name}`}
						onClick={onDelete}
						variant="danger"
					>
						<TrashIcon />
					</IconButton>
				</div>
			</td>
		</tr>
	);
}
