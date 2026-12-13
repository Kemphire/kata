import { TrashIcon } from "#/components/icons";
import { Button } from "#/components/ui/button";
import { Dialog } from "#/components/ui/dialog";
import { Spinner } from "#/components/ui/feedback";
import { formatEventDate } from "#/lib/format";
import { useDeleteEvent } from "#/lib/queries";
import type { Event } from "#/lib/schemas";

/**
 * Delete confirmation. All mutating state (pending, error, result) lives in
 * the delete mutation; the dialog only decides when it's open.
 */
export function DeleteEventDialog({
	event,
	onClose,
}: {
	event: Event;
	onClose: () => void;
}) {
	const deleteMutation = useDeleteEvent();

	const confirm = () => {
		deleteMutation.mutate(event.id, { onSuccess: onClose });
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
					<span className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-base border-2 border-danger bg-danger-soft text-danger-foreground">
						<TrashIcon className="size-4" />
					</span>
					<div className="pr-8">
						<h2 id="delete-event-title" className="text-base font-heading">
							Delete “{event.name}”?
						</h2>
						<p className="mt-1 text-sm text-muted-foreground">
							{formatEventDate(event.starts_at)} at {event.venue}. The event
							leaves the catalog and can no longer be booked.
						</p>
					</div>
				</div>
				{deleteMutation.error ? (
					<p className="mt-4 text-sm text-danger-foreground" role="alert">
						{deleteMutation.error.message}
					</p>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button variant="secondary" onClick={onClose}>
						Keep event
					</Button>
					<Button
						variant="danger-solid"
						onClick={confirm}
						disabled={deleteMutation.isPending}
					>
						{deleteMutation.isPending ? <Spinner /> : null}
						{deleteMutation.isPending ? "Deleting…" : "Delete event"}
					</Button>
				</div>
			</div>
		</Dialog>
	);
}
