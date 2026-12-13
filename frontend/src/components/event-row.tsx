import { useState } from "react";
import { BookDialog } from "#/components/book-dialog";
import { ClockIcon } from "#/components/icons";
import { Button } from "#/components/ui/button";
import {
	formatDay,
	formatEventTime,
	formatMonth,
	formatPrice,
	formatWeekday,
	isPast,
} from "#/lib/format";
import type { Event, EventCategory } from "#/lib/schemas";

const CATEGORY_LABEL: Record<EventCategory, string> = {
	concert: "Concert",
	conference: "Conference",
	sports: "Sports",
	theatre: "Theatre",
};

/** Category chips: muted pastel fills keyed by the `.chip-*` families. */
export function CategoryChip({ category }: { category: EventCategory }) {
	return (
		<span
			className={`label-voice inline-flex items-center rounded-base border-2 border-border px-2 py-0.5 chip-${category}`}
		>
			{CATEGORY_LABEL[category]}
		</span>
	);
}

export function EventRow({ event }: { event: Event }) {
	const [booking, setBooking] = useState(false);
	const started = isPast(event.starts_at);
	// `null` means the API didn't report availability (booking payloads);
	// only a reported zero counts as sold out.
	const soldOut = event.seats_remaining === 0;

	const bookState = started
		? {
				disabled: true,
				label: "Started",
				title: "This event has already started",
			}
		: soldOut
			? {
					disabled: true,
					label: "Sold out",
					title: "No seats left for this event",
				}
			: { disabled: false, label: "Book", title: undefined };

	return (
		<li className="rise-in transition-colors hover:bg-background">
			<div className="flex items-center gap-3 px-3 py-3 sm:gap-5 sm:px-5 sm:py-3.5">
				{/* Timetable date column */}
				<div className="flex w-14 shrink-0 flex-col items-center border-r-2 border-border pr-3 sm:w-[72px]">
					<span className="tnum text-xl font-heading leading-none">
						{formatDay(event.starts_at)}
					</span>
					<span className="label-voice mt-1 text-muted-foreground">
						{formatMonth(event.starts_at)}
					</span>
					<span className="text-[11px] text-muted-foreground">
						{formatWeekday(event.starts_at)}
					</span>
				</div>

				<div className="min-w-0 flex-1">
					<div className="flex flex-wrap items-center gap-x-2.5 gap-y-1">
						<h3 className="text-[15px] font-medium">{event.name}</h3>
						<CategoryChip category={event.category} />
					</div>
					<p className="mt-1 truncate text-[13px] text-muted-foreground">
						{formatEventTime(event.starts_at)} · {event.venue}
					</p>
					<p className="tnum mt-0.5 text-[13px] text-muted-foreground">
						{soldOut
							? "No seats left"
							: event.seats_remaining !== null
								? `${event.seats_remaining} of ${event.capacity} seats left`
								: "Seat availability not reported"}
					</p>
				</div>

				<div className="flex shrink-0 flex-col items-end gap-2 sm:flex-row sm:items-center sm:gap-5">
					<span className="tnum text-sm font-medium sm:w-20 sm:text-right">
						{formatPrice(event.ticket_price)}
					</span>
					{/* A button the visitor can't press stays on screen, disabled,
					    with the reason in its label and title. */}
					<Button
						variant={bookState.disabled ? "secondary" : "primary"}
						size="sm"
						disabled={bookState.disabled}
						title={bookState.title}
						className="h-9"
						onClick={() => setBooking(true)}
					>
						{started ? <ClockIcon /> : null}
						{bookState.label}
					</Button>
				</div>
			</div>
			{booking ? (
				<BookDialog event={event} onClose={() => setBooking(false)} />
			) : null}
		</li>
	);
}
