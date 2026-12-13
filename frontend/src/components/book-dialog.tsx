import { Link } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { CheckIcon } from "#/components/icons";
import {
	Button,
	Dialog,
	DialogHeader,
	Spinner,
	Stepper,
} from "#/components/ui";
import { bookEvent } from "#/lib/bookings";
import { formatEventTime, formatLongDate, formatPrice } from "#/lib/format";
import type { Booking, Event } from "#/lib/types";

const MAX_TICKETS = 10;

type Phase = "form" | "success";

export function BookDialog({
	event,
	open,
	onClose,
}: {
	event: Event | null;
	open: boolean;
	onClose: () => void;
}) {
	const [quantity, setQuantity] = useState(1);
	const [phase, setPhase] = useState<Phase>("form");
	const [booking, setBooking] = useState<Booking | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [submitting, setSubmitting] = useState(false);

	// Reset the flow whenever the dialog opens for an event.
	useEffect(() => {
		if (open) {
			setQuantity(1);
			setPhase("form");
			setBooking(null);
			setError(null);
			setSubmitting(false);
		}
	}, [open]);

	if (!event) return null;

	const cap = Math.min(MAX_TICKETS, event.capacity);
	const total = event.ticket_price * quantity;

	const submit = async () => {
		setSubmitting(true);
		setError(null);
		try {
			const result = await bookEvent(event.id, quantity);
			setBooking(result);
			setPhase("success");
		} catch (cause) {
			setError(
				cause instanceof Error
					? cause.message
					: "Booking failed. Please try again.",
			);
		} finally {
			setSubmitting(false);
		}
	};

	return (
		<Dialog
			open={open}
			onClose={onClose}
			labelledBy="book-dialog-title"
			width="max-w-sm"
		>
			{phase === "form" ? (
				<>
					<DialogHeader
						id="book-dialog-title"
						title="Book tickets"
						subtitle={`${event.name} · ${formatLongDate(event.starts_at)} · ${formatEventTime(event.starts_at)}`}
					/>
					<div className="flex flex-col gap-5 px-6 py-5">
						<div className="flex items-center justify-between gap-4">
							<div>
								<p className="text-[13px] font-medium text-ink-soft">Tickets</p>
								<p className="text-xs text-ink-faint">
									{formatPrice(event.ticket_price)} each
								</p>
							</div>
							<Stepper
								label="Number of tickets"
								value={quantity}
								min={1}
								max={cap}
								disabled={submitting}
								onChange={setQuantity}
							/>
						</div>
						<div className="flex items-center justify-between border-t border-line pt-4">
							<span className="text-[13px] font-medium text-ink-soft">
								Total
							</span>
							<span className="tnum text-lg font-semibold text-ink">
								{formatPrice(total)}
							</span>
						</div>
						{error ? (
							<p className="text-sm text-danger-700" role="alert">
								{error}
							</p>
						) : null}
						<Button onClick={submit} disabled={submitting}>
							{submitting ? <Spinner /> : null}
							{submitting
								? "Booking…"
								: `Book ${quantity} ${quantity === 1 ? "ticket" : "tickets"}`}
						</Button>
					</div>
				</>
			) : (
				<div className="flex flex-col items-center gap-4 px-6 py-8 text-center">
					<span className="flex size-11 items-center justify-center rounded-full bg-accent-100 text-accent-700">
						<CheckIcon className="size-5" />
					</span>
					<div>
						<h2
							id="book-dialog-title"
							className="text-base font-semibold text-ink"
						>
							You're booked
						</h2>
						<p className="tnum mt-1 text-sm text-ink-mute">
							{booking?.tickets} {booking?.tickets === 1 ? "ticket" : "tickets"}{" "}
							· {booking ? formatPrice(booking.total_price) : ""} · {event.name}
						</p>
					</div>
					<div className="flex w-full flex-col gap-2">
						<Link
							to="/bookings"
							onClick={onClose}
							className="inline-flex h-10 w-full items-center justify-center rounded-[var(--radius-control)] bg-accent-600 text-sm font-medium text-white transition-colors hover:bg-accent-700"
						>
							View my bookings
						</Link>
						<Button variant="ghost" onClick={onClose}>
							Done
						</Button>
					</div>
				</div>
			)}
		</Dialog>
	);
}
