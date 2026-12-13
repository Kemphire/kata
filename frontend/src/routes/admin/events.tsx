import { createFileRoute } from "@tanstack/react-router";
import { useCallback, useEffect, useMemo, useState } from "react";
import { AddSeatsDialog } from "#/components/admin/add-seats-dialog";
import { EventFormDialog } from "#/components/admin/event-form-dialog";
import { CategoryChip } from "#/components/event-row";
import {
	PencilIcon,
	PlusIcon,
	SearchIcon,
	SeatPlusIcon,
	TrashIcon,
} from "#/components/icons";
import {
	Button,
	Dialog,
	EmptyState,
	ErrorPanel,
	IconButton,
	Select,
	Spinner,
	TextInput,
} from "#/components/ui";
import { deleteEvent, searchEvents } from "#/lib/events";
import {
	formatEventDate,
	formatEventTime,
	formatPrice,
	isPast,
} from "#/lib/format";
import { EVENT_CATEGORIES, type Event, type EventCategory } from "#/lib/types";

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

function AdminEvents() {
	const [nameInput, setNameInput] = useState("");
	const [name, setName] = useState("");
	const [category, setCategory] = useState<"" | EventCategory>("");

	const [events, setEvents] = useState<Event[] | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [loading, setLoading] = useState(true);

	const [formEvent, setFormEvent] = useState<Event | "new" | null>(null);
	const [seatsEvent, setSeatsEvent] = useState<Event | null>(null);
	const [deleteEvent, setDeleteEvent] = useState<Event | null>(null);

	useEffect(() => {
		const timer = setTimeout(() => setName(nameInput.trim()), 250);
		return () => clearTimeout(timer);
	}, [nameInput]);

	const load = useCallback(
		async (signal?: AbortSignal) => {
			setLoading(true);
			try {
				// Admin catalog: no upcoming filter, past events stay manageable.
				const data = await searchEvents(
					{ name, category, upcomingOnly: false },
					signal,
				);
				setEvents(data);
				setError(null);
			} catch (cause) {
				if (signal?.aborted) return;
				setError(
					cause instanceof Error ? cause.message : "Couldn't load events.",
				);
			} finally {
				if (!signal?.aborted) setLoading(false);
			}
		},
		[name, category],
	);

	useEffect(() => {
		const controller = new AbortController();
		load(controller.signal);
		return () => controller.abort();
	}, [load]);

	const sorted = useMemo(
		() =>
			[...(events ?? [])].sort(
				(a, b) =>
					new Date(a.starts_at).getTime() - new Date(b.starts_at).getTime(),
			),
		[events],
	);

	const refresh = () => load();

	return (
		<>
			<header className="rise-in flex flex-wrap items-center justify-between gap-3">
				<div className="flex items-baseline gap-3">
					<h1 className="text-2xl font-semibold tracking-[-0.02em] text-ink">
						Events
					</h1>
					<span className="tnum text-sm text-ink-mute">
						{loading ? "Loading…" : `${sorted.length} in catalog`}
					</span>
				</div>
				<Button onClick={() => setFormEvent("new")}>
					<PlusIcon className="size-4" />
					New event
				</Button>
			</header>

			<search className="rise-in mt-5 flex flex-wrap items-center gap-2 rounded-xl border border-line bg-card p-2 shadow-[var(--shadow-card)]">
				<div className="relative min-w-52 flex-1">
					<SearchIcon className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-ink-faint" />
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
				{nameInput || category ? (
					<Button
						variant="ghost"
						size="sm"
						onClick={() => {
							setNameInput("");
							setName("");
							setCategory("");
						}}
					>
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
				<div className="mt-5 flex flex-col gap-2" aria-hidden>
					{[0, 1, 2, 3, 4].map((i) => (
						<div
							key={i}
							className="h-12 animate-pulse rounded-lg border border-line bg-card"
						/>
					))}
				</div>
			) : sorted.length === 0 ? (
				<div className="mt-5">
					<EmptyState
						title={name || category ? "No events match" : "No events yet"}
						detail={
							name || category
								? "Nothing in the catalog matches these filters."
								: "Create your first event to open the box office."
						}
						action={
							name || category ? undefined : (
								<Button onClick={() => setFormEvent("new")}>
									<PlusIcon className="size-4" />
									New event
								</Button>
							)
						}
					/>
				</div>
			) : (
				<div className="mt-5 overflow-hidden rounded-xl border border-line bg-card shadow-[var(--shadow-card)]">
					<div className="overflow-x-auto">
						<table className="w-full min-w-[860px] text-sm">
							<thead>
								<tr className="border-b border-line">
									<th className="label-voice px-4 py-3 text-left font-semibold text-ink-faint">
										Code
									</th>
									<th className="label-voice px-4 py-3 text-left font-semibold text-ink-faint">
										Event
									</th>
									<th className="label-voice px-4 py-3 text-left font-semibold text-ink-faint">
										Category
									</th>
									<th className="label-voice px-4 py-3 text-left font-semibold text-ink-faint">
										Starts
									</th>
									<th className="label-voice px-4 py-3 text-right font-semibold text-ink-faint">
										Price
									</th>
									<th className="label-voice px-4 py-3 text-right font-semibold text-ink-faint">
										Capacity
									</th>
									<th className="px-4 py-3">
										<span className="sr-only">Actions</span>
									</th>
								</tr>
							</thead>
							<tbody className="divide-y divide-line">
								{sorted.map((event) => (
									<EventTableRow
										key={event.id}
										event={event}
										onEdit={() => setFormEvent(event)}
										onSeats={() => setSeatsEvent(event)}
										onDelete={() => setDeleteEvent(event)}
									/>
								))}
							</tbody>
						</table>
					</div>
				</div>
			)}

			<EventFormDialog
				event={formEvent === "new" ? null : formEvent}
				open={formEvent !== null}
				onClose={() => setFormEvent(null)}
				onSaved={refresh}
			/>
			<AddSeatsDialog
				event={seatsEvent}
				open={seatsEvent !== null}
				onClose={() => setSeatsEvent(null)}
				onSaved={refresh}
			/>
			<DeleteEventDialog
				event={deleteEvent}
				onClose={() => setDeleteEvent(null)}
				onDeleted={refresh}
			/>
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
		<tr className="group transition-colors hover:bg-accent-50/60">
			<td className="tnum px-4 py-3 align-top font-medium text-ink-mute">
				{event.event_code}
			</td>
			<td className="px-4 py-3 align-top">
				<p className="font-semibold tracking-[-0.01em] text-ink">
					{event.name}
				</p>
				<p className="text-[13px] text-ink-mute">{event.venue}</p>
			</td>
			<td className="px-4 py-3 align-top">
				<CategoryChip category={event.category} />
			</td>
			<td className="tnum px-4 py-3 align-top text-ink-soft">
				{formatEventDate(event.starts_at)}
				<span className="block text-[13px] text-ink-faint">
					{formatEventTime(event.starts_at)}
					{started ? " · started" : ""}
				</span>
			</td>
			<td className="tnum px-4 py-3 text-right align-top text-ink-soft">
				{formatPrice(event.ticket_price)}
			</td>
			<td className="tnum px-4 py-3 text-right align-top text-ink-soft">
				{event.capacity}
			</td>
			<td className="px-4 py-2 align-top">
				<div className="flex items-center justify-end gap-1">
					<IconButton label={`Edit ${event.name}`} onClick={onEdit}>
						<PencilIcon />
					</IconButton>
					<IconButton label={`Add seats to ${event.name}`} onClick={onSeats}>
						<SeatPlusIcon />
					</IconButton>
					<IconButton
						label={`Delete ${event.name}`}
						onClick={onDelete}
						className="hover:bg-danger-100 hover:text-danger-700"
					>
						<TrashIcon />
					</IconButton>
				</div>
			</td>
		</tr>
	);
}

function DeleteEventDialog({
	event,
	onClose,
	onDeleted,
}: {
	event: Event | null;
	onClose: () => void;
	onDeleted: () => void;
}) {
	const [deleting, setDeleting] = useState(false);
	const [error, setError] = useState<string | null>(null);

	useEffect(() => {
		if (event) {
			setDeleting(false);
			setError(null);
		}
	}, [event]);

	if (!event) return null;

	const confirm = async () => {
		setDeleting(true);
		setError(null);
		try {
			await deleteEvent(event.id);
			onDeleted();
			onClose();
		} catch (cause) {
			setError(
				cause instanceof Error ? cause.message : "Couldn't delete this event.",
			);
		} finally {
			setDeleting(false);
		}
	};

	return (
		<Dialog
			open
			onClose={onClose}
			labelledBy="delete-event-title"
			width="max-w-sm"
		>
			<div className="px-6 py-6">
				<div className="flex items-start gap-3">
					<span className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full bg-danger-100 text-danger-700">
						<TrashIcon className="size-4" />
					</span>
					<div className="pr-8">
						<h2
							id="delete-event-title"
							className="text-base font-semibold text-ink"
						>
							Delete “{event.name}”?
						</h2>
						<p className="mt-1 text-sm text-ink-mute">
							{formatEventDate(event.starts_at)} at {event.venue}. The event
							leaves the catalog and can no longer be booked.
						</p>
					</div>
				</div>
				{error ? (
					<p className="mt-4 text-sm text-danger-700" role="alert">
						{error}
					</p>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button variant="secondary" onClick={onClose}>
						Keep event
					</Button>
					<Button variant="danger-solid" onClick={confirm} disabled={deleting}>
						{deleting ? <Spinner /> : null}
						{deleting ? "Deleting…" : "Delete event"}
					</Button>
				</div>
			</div>
		</Dialog>
	);
}
