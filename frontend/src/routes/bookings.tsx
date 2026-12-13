import { createFileRoute, Link, redirect } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { AppShell } from "#/components/app-shell";
import { CancelBookingDialog } from "#/components/cancel-booking-dialog";
import { CategoryChip } from "#/components/event-row";
import { Button } from "#/components/ui/button";
import { EmptyState, ErrorPanel } from "#/components/ui/feedback";
import { Badge, Skeleton } from "#/components/ui/misc";
import { getSessionSnapshot } from "#/lib/auth";
import {
	formatDay,
	formatEventDate,
	formatEventTime,
	formatMonth,
	formatPrice,
	formatWeekday,
	isPast,
} from "#/lib/format";
import { useMyBookings } from "#/lib/queries";
import type { Booking } from "#/lib/schemas";

export const Route = createFileRoute("/bookings")({
	beforeLoad: ({ location }) => {
		if (!getSessionSnapshot()) {
			throw redirect({
				to: "/login",
				search: { redirect: location.pathname },
			});
		}
	},
	component: MyBookings,
});

/** Booking list: one query hook; rows decide nothing about the data. */
function MyBookings() {
	const { data: bookings, isPending, error, refetch } = useMyBookings();

	// Newest booking first.
	const sorted = useMemo(
		() =>
			[...(bookings ?? [])].sort(
				(a, b) =>
					new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
			),
		[bookings],
	);

	const confirmable = (booking: Booking) =>
		booking.status === "confirmed" && !isPast(booking.event.starts_at);

	return (
		<AppShell>
			<header className="rise-in flex flex-wrap items-baseline justify-between gap-2">
				<h1 className="text-2xl">My Bookings</h1>
				<p className="tnum text-sm text-muted-foreground">
					{isPending
						? "Loading…"
						: `${sorted.filter((b) => b.status === "confirmed").length} confirmed`}
				</p>
			</header>

			{error ? (
				<div className="mt-5">
					<ErrorPanel message={error.message} onRetry={() => refetch()} />
				</div>
			) : null}
			{isPending ? (
				<div className="mt-5 flex flex-col gap-3" aria-hidden>
					{[0, 1, 2].map((i) => (
						<Skeleton key={i} className="h-16" />
					))}
				</div>
			) : sorted.length === 0 ? (
				<div className="mt-5">
					<EmptyState
						title="No bookings yet"
						detail="When you book tickets, they show up here — and you can cancel until an event starts."
						action={
							<Link
								to="/"
								className="inline-flex h-10 items-center justify-center rounded-base border-2 border-border bg-main px-4 text-sm font-medium text-main-foreground shadow-shadow transition-all hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
							>
								Browse events
							</Link>
						}
					/>
				</div>
			) : (
				<ul className="mt-5 divide-y-2 divide-border overflow-hidden rounded-base border-2 border-border bg-secondary-background shadow-shadow">
					{sorted.map((booking) => (
						<BookingRow
							key={booking.id}
							booking={booking}
							cancellable={confirmable(booking)}
						/>
					))}
				</ul>
			)}
		</AppShell>
	);
}

function BookingRow({
	booking,
	cancellable,
}: {
	booking: Booking;
	cancellable: boolean;
}) {
	const [confirming, setConfirming] = useState(false);
	const { event } = booking;
	const started = isPast(event.starts_at);

	return (
		<li className="rise-in transition-colors hover:bg-background">
			<div className="flex items-center gap-3 px-3 py-3 sm:gap-5 sm:px-5 sm:py-4">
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
						{booking.status === "cancelled" ? (
							<Badge tone="muted">Cancelled</Badge>
						) : started ? (
							<Badge tone="outline">
								{formatEventDate(event.starts_at)} · started
							</Badge>
						) : (
							<Badge tone="tint">Confirmed</Badge>
						)}
					</div>
					<p className="mt-1 truncate text-[13px] text-muted-foreground">
						{formatEventTime(event.starts_at)} · {event.venue}
					</p>
				</div>

				<div className="flex shrink-0 flex-col items-end gap-2 sm:flex-row sm:items-center sm:gap-5">
					<span className="tnum sm:w-32 sm:text-right">
						<span className="font-medium whitespace-nowrap">
							{formatPrice(booking.total_price)}
						</span>
						<span className="block text-xs text-muted-foreground sm:inline whitespace-nowrap">
							{" "}
							· {booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}
						</span>
					</span>
					{/* Not cancellable is still a button: disabled, labelled with
					    the reason, never a dash placeholder. */}
					<Button
						variant="danger"
						size="sm"
						className="h-9"
						disabled={!cancellable}
						title={
							cancellable
								? undefined
								: booking.status === "cancelled"
									? "This booking is already cancelled"
									: "This event has already started"
						}
						onClick={() => setConfirming(true)}
					>
						{booking.status === "cancelled" ? "Cancelled" : "Cancel"}
					</Button>
				</div>
			</div>

			{confirming ? (
				<CancelBookingDialog
					booking={booking}
					onClose={() => setConfirming(false)}
				/>
			) : null}
		</li>
	);
}
