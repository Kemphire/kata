import { CloseIcon } from "#/components/icons";
import { Button } from "#/components/ui/button";
import { Dialog } from "#/components/ui/dialog";
import { Spinner } from "#/components/ui/feedback";
import { formatPrice } from "#/lib/format";
import { useCancelBooking } from "#/lib/queries";
import type { Booking } from "#/lib/schemas";

/**
 * Cancel confirmation for a booking. The mutation owns pending/error
 * state; the row only decides when the dialog is open.
 */
export function CancelBookingDialog({
	booking,
	onClose,
}: {
	booking: Booking;
	onClose: () => void;
}) {
	const cancelMutation = useCancelBooking();
	const { event } = booking;

	const cancel = () => {
		cancelMutation.mutate(booking.id, { onSuccess: onClose });
	};

	return (
		<Dialog
			open
			onClose={onClose}
			labelledBy="cancel-dialog-title"
			width="max-w-sm"
		>
			<div className="px-6 py-6">
				<div className="flex items-start gap-3">
					<span className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-base border-2 border-danger bg-danger-soft text-danger-foreground">
						<CloseIcon className="size-4" />
					</span>
					<div className="pr-8">
						<h2 id="cancel-dialog-title" className="text-base font-heading">
							Cancel this booking?
						</h2>
						<p className="tnum mt-1 text-sm text-muted-foreground">
							{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}{" "}
							for {event.name} · {formatPrice(booking.total_price)}. Your seats
							go back on sale.
						</p>
					</div>
				</div>
				{cancelMutation.error ? (
					<p className="mt-4 text-sm text-danger-foreground" role="alert">
						{cancelMutation.error.message}
					</p>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button variant="secondary" onClick={onClose}>
						Keep booking
					</Button>
					<Button
						variant="danger-solid"
						onClick={cancel}
						disabled={cancelMutation.isPending}
					>
						{cancelMutation.isPending ? <Spinner /> : null}
						{cancelMutation.isPending ? "Cancelling…" : "Cancel booking"}
					</Button>
				</div>
			</div>
		</Dialog>
	);
}
