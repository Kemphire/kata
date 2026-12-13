import { Link } from "@tanstack/react-router";
import { useState } from "react";
import { CheckIcon } from "#/components/icons";
import { Button } from "#/components/ui/button";
import { Dialog, DialogHeader } from "#/components/ui/dialog";
import { Spinner } from "#/components/ui/feedback";
import { Stepper } from "#/components/ui/misc";
import { formatEventTime, formatLongDate, formatPrice } from "#/lib/format";
import { useBookEvent } from "#/lib/queries";
import type { Event } from "#/lib/schemas";

/**
 * Ticket-booking flow. The mutation owns submitting/error/result; the
 * success phase derives from `bookMutation.isSuccess`, and the only local
 * state is the stepper value — a pure UI concern. Mounted only while open,
 * so every open starts a fresh flow.
 */
export function BookDialog({
	event,
	onClose,
}: {
	event: Event;
	onClose: () => void;
}) {
	const bookMutation = useBookEvent();
	const [quantity, setQuantity] = useState(1);

	// The stepper caps at the seats actually left; when the API doesn't
	// report availability (null), booking is blocked and the backend stays
	// the enforcer — its error surfaces here if a race gets there first.
	const cap = Math.max(0, event.seats_remaining ?? 0);
	const total = event.ticket_price * quantity;
	const booking = bookMutation.data;

	const submit = () => {
		bookMutation.mutate({ eventId: event.id, tickets: quantity });
	};

	return (
		<Dialog
			open
			onClose={onClose}
			labelledBy="book-dialog-title"
			width="max-w-sm"
		>
			{!booking ? (
				<>
					<DialogHeader
						id="book-dialog-title"
						title="Book tickets"
						subtitle={`${event.name} · ${formatLongDate(event.starts_at)} · ${formatEventTime(event.starts_at)}`}
					/>
					<div className="flex flex-col gap-5 px-6 py-5">
						<div className="flex items-center justify-between gap-4">
							<div>
								<p className="text-[13px] font-medium">Tickets</p>
								<p className="text-xs text-muted-foreground">
									{formatPrice(event.ticket_price)} each
								</p>
							</div>
							<Stepper
								label="Number of tickets"
								value={quantity}
								min={1}
								max={cap}
								disabled={bookMutation.isPending}
								onChange={setQuantity}
							/>
						</div>
						<div className="flex items-center justify-between border-t-2 border-border pt-4">
							<span className="text-[13px] font-medium">Total</span>
							<span className="tnum text-lg font-heading">
								{formatPrice(total)}
							</span>
						</div>
						{bookMutation.error ? (
							<p className="text-sm text-danger-foreground" role="alert">
								{bookMutation.error.message}
							</p>
						) : null}
						<Button
							onClick={submit}
							disabled={bookMutation.isPending || cap <= 0}
						>
							{bookMutation.isPending ? <Spinner /> : null}
							{bookMutation.isPending
								? "Booking…"
								: `Book ${quantity} ${quantity === 1 ? "ticket" : "tickets"}`}
						</Button>
					</div>
				</>
			) : (
				<div className="flex flex-col items-center gap-4 px-6 py-9 text-center">
					<span className="flex size-12 items-center justify-center rounded-base border-2 border-border bg-main text-main-foreground shadow-shadow">
						<CheckIcon className="size-5" />
					</span>
					<div>
						<h2 id="book-dialog-title" className="text-2xl font-heading">
							You're booked
						</h2>
						<p className="tnum mt-1 text-sm text-muted-foreground">
							{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"} ·{" "}
							{formatPrice(booking.total_price)} · {event.name}
						</p>
					</div>
					<div className="flex w-full flex-col gap-2">
						<Link
							to="/bookings"
							onClick={onClose}
							className="inline-flex h-10 w-full items-center justify-center rounded-base border-2 border-border bg-main px-4 text-sm font-medium text-main-foreground shadow-shadow transition-all hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
						>
							View my bookings
						</Link>
						<Button variant="secondary" onClick={onClose}>
							Done
						</Button>
					</div>
				</div>
			)}
		</Dialog>
	);
}
