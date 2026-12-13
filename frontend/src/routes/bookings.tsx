import { createFileRoute, Link, redirect } from "@tanstack/react-router";
import { useCallback, useEffect, useMemo, useState } from "react";
import { AppShell } from "#/components/app-shell";
import { CategoryChip } from "#/components/event-row";
import { CloseIcon } from "#/components/icons";
import {
	Badge,
	Button,
	Dialog,
	EmptyState,
	ErrorPanel,
	Spinner,
} from "#/components/ui";
import { getSessionSnapshot } from "#/lib/auth";
import { cancelBooking, fetchMyBookings } from "#/lib/bookings";
import {
	formatDay,
	formatEventDate,
	formatEventTime,
	formatMonth,
	formatPrice,
	formatWeekday,
	isPast,
} from "#/lib/format";
import type { Booking } from "#/lib/types";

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

function MyBookings() {
	const [bookings, setBookings] = useState<Booking[] | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [loading, setLoading] = useState(true);

	const load = useCallback(async (signal?: AbortSignal) => {
		setLoading(true);
		try {
			const data = await fetchMyBookings(signal);
			setBookings(data);
			setError(null);
		} catch (cause) {
			if (signal?.aborted) return;
			setError(
				cause instanceof Error ? cause.message : "Couldn't load your bookings.",
			);
		} finally {
			if (!signal?.aborted) setLoading(false);
		}
	}, []);

	useEffect(() => {
		const controller = new AbortController();
		load(controller.signal);
		return () => controller.abort();
	}, [load]);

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
				<h1 className="text-2xl font-semibold tracking-[-0.02em] text-ink">
					My Bookings
				</h1>
				<p className="tnum text-sm text-ink-mute">
					{loading
						? "Loading…"
						: `${sorted.filter((b) => b.status === "confirmed").length} confirmed`}
				</p>
			</header>

			{error ? (
				<div className="mt-5">
					<ErrorPanel message={error} onRetry={() => load()} />
				</div>
			) : null}
			{loading ? (
				<div className="mt-5 flex flex-col gap-3" aria-hidden>
					{[0, 1, 2].map((i) => (
						<div
							key={i}
							className="flex h-16 animate-pulse rounded-xl border border-line bg-card px-5"
						>
							<div className="my-auto h-8 w-10 rounded bg-canvas-deep" />
							<div className="my-auto ml-5 h-3 w-1/3 rounded bg-canvas-deep" />
						</div>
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
								className="inline-flex h-10 items-center justify-center rounded-[var(--radius-control)] bg-accent-600 px-4 text-sm font-medium text-white transition-colors hover:bg-accent-700"
							>
								Browse events
							</Link>
						}
					/>
				</div>
			) : (
				<ul className="mt-5 divide-y divide-line overflow-hidden rounded-xl border border-line bg-card shadow-[var(--shadow-card)]">
					{sorted.map((booking) => (
						<BookingRow
							key={booking.id}
							booking={booking}
							cancellable={confirmable(booking)}
							onCancelled={() => load()}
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
	onCancelled,
}: {
	booking: Booking;
	cancellable: boolean;
	onCancelled: () => void;
}) {
	const [confirming, setConfirming] = useState(false);
	const [cancelling, setCancelling] = useState(false);
	const [error, setError] = useState<string | null>(null);
	const { event } = booking;
	const started = isPast(event.starts_at);

	const cancel = async () => {
		setCancelling(true);
		setError(null);
		try {
			await cancelBooking(booking.id);
			setConfirming(false);
			onCancelled();
		} catch (cause) {
			setError(
				cause instanceof Error
					? cause.message
					: "Couldn't cancel this booking.",
			);
		} finally {
			setCancelling(false);
		}
	};

	return (
		<li className="rise-in transition-colors hover:bg-accent-50/60">
			<div className="flex items-center gap-3 px-3 py-3 sm:gap-5 sm:px-5 sm:py-4">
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
					<p className="mt-1 truncate text-[13px] text-ink-mute">
						{formatEventTime(event.starts_at)} · {event.venue}
					</p>
				</div>

				<div className="flex shrink-0 flex-col items-end gap-2 sm:flex-row sm:items-center sm:gap-5">
					<span className="tnum text-sm text-ink-soft sm:w-28 sm:text-right">
						<span className="font-semibold">
							{formatPrice(booking.total_price)}
						</span>
						<span className="block text-xs text-ink-faint sm:inline">
							{" "}
							· {booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}
						</span>
					</span>
					{cancellable ? (
						<Button
							variant="danger"
							size="sm"
							className="h-9"
							onClick={() => setConfirming(true)}
						>
							Cancel
						</Button>
					) : (
						<span className="hidden h-9 items-center text-[13px] text-ink-faint sm:inline-flex sm:w-[4.5rem] sm:justify-center">
							—
						</span>
					)}
				</div>
			</div>

			<Dialog
				open={confirming}
				onClose={() => setConfirming(false)}
				labelledBy="cancel-dialog-title"
				width="max-w-sm"
			>
				<div className="px-6 py-6">
					<div className="flex items-start gap-3">
						<span className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full bg-danger-100 text-danger-700">
							<CloseIcon className="size-4" />
						</span>
						<div className="pr-8">
							<h2
								id="cancel-dialog-title"
								className="text-base font-semibold text-ink"
							>
								Cancel this booking?
							</h2>
							<p className="tnum mt-1 text-sm text-ink-mute">
								{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}{" "}
								for {event.name} · {formatPrice(booking.total_price)}. Your
								seats go back on sale.
							</p>
						</div>
					</div>
					{error ? (
						<p className="mt-4 text-sm text-danger-700" role="alert">
							{error}
						</p>
					) : null}
					<div className="mt-5 flex justify-end gap-2">
						<Button variant="secondary" onClick={() => setConfirming(false)}>
							Keep booking
						</Button>
						<Button
							variant="danger-solid"
							onClick={cancel}
							disabled={cancelling}
						>
							{cancelling ? <Spinner /> : null}
							{cancelling ? "Cancelling…" : "Cancel booking"}
						</Button>
					</div>
				</div>
			</Dialog>
		</li>
	);
}
