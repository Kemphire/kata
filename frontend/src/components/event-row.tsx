import { useState } from "react";
import { BookDialog } from "#/components/book-dialog";
import { ClockIcon } from "#/components/icons";
import { Button } from "#/components/ui";
import {
	formatDay,
	formatEventTime,
	formatMonth,
	formatPrice,
	formatWeekday,
	isPast,
} from "#/lib/format";
import { isSoldOut } from "#/lib/sold-out";
import type { Event, EventCategory } from "#/lib/types";

const CATEGORY_LABEL: Record<EventCategory, string> = {
	concert: "Concert",
	conference: "Conference",
	sports: "Sports",
	theatre: "Theatre",
};

/** Category chips stay inside the single violet family; depth separates them. */
const CATEGORY_DOT: Record<EventCategory, string> = {
	concert: "bg-accent-700",
	conference: "bg-accent-400",
	sports: "bg-accent-300",
	theatre: "bg-accent-900",
};

export function CategoryChip({ category }: { category: EventCategory }) {
	return (
		<span className="label-voice inline-flex items-center gap-1.5 rounded-full bg-accent-100 px-2 py-1 text-accent-800">
			<span
				aria-hidden
				className={`size-1.5 rounded-full ${CATEGORY_DOT[category]}`}
			/>
			{CATEGORY_LABEL[category]}
		</span>
	);
}

export function EventRow({ event }: { event: Event }) {
	const [booking, setBooking] = useState(false);
	const started = isPast(event.starts_at);
	const soldOut = isSoldOut(event.id);

	const bookState = started
		? { disabled: true, label: "Started" }
		: soldOut
			? { disabled: true, label: "Sold out" }
			: { disabled: false, label: "Book" };

	return (
		<li className="rise-in transition-colors hover:bg-accent-50/60">
			<div className="flex items-center gap-3 px-3 py-3 sm:gap-5 sm:px-5 sm:py-4">
				{/* Timetable date column */}
				<div className="flex w-14 shrink-0 flex-col items-center border-r border-line pr-3 sm:w-[72px]">
					<span className="tnum text-xl font-semibold leading-none text-ink">
						{formatDay(event.starts_at)}
					</span>
					<span className="label-voice mt-1 text-ink-faint">
						{formatMonth(event.starts_at)}
					</span>
					<span className="text-[11px] text-ink-mute">
						{formatWeekday(event.starts_at)}
					</span>
				</div>

				<div className="min-w-0 flex-1">
					<div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
						<h3 className="text-[15px] font-semibold tracking-[-0.01em] text-ink">
							{event.name}
						</h3>
						<CategoryChip category={event.category} />
					</div>
					<p className="mt-1 truncate text-[13px] text-ink-mute">
						{formatEventTime(event.starts_at)} · {event.venue}
					</p>
				</div>

				<div className="flex shrink-0 flex-col items-end gap-2 sm:flex-row sm:items-center sm:gap-5">
					<span className="tnum text-sm font-semibold text-ink-soft sm:w-20 sm:text-right">
						{formatPrice(event.ticket_price)}
					</span>
					{bookState.disabled ? (
						<span className="inline-flex h-9 items-center gap-1.5 rounded-[var(--radius-control)] px-3 text-[13px] font-medium text-ink-faint">
							{started ? <ClockIcon className="size-3.5" /> : null}
							{bookState.label}
						</span>
					) : (
						<Button size="sm" className="h-9" onClick={() => setBooking(true)}>
							{bookState.label}
						</Button>
					)}
				</div>
			</div>
			<BookDialog
				event={event}
				open={booking}
				onClose={() => setBooking(false)}
			/>
		</li>
	);
}
