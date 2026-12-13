import { type FormEvent, useEffect, useState } from "react";
import {
	Button,
	Dialog,
	DialogHeader,
	ErrorPanel,
	Field,
	Spinner,
	TextInput,
} from "#/components/ui";
import { addSeats } from "#/lib/events";
import { formatEventDate } from "#/lib/format";
import type { Event } from "#/lib/types";

export function AddSeatsDialog({
	event,
	open,
	onClose,
	onSaved,
}: {
	event: Event | null;
	open: boolean;
	onClose: () => void;
	onSaved: () => void;
}) {
	const [seats, setSeats] = useState("");
	const [error, setError] = useState<string | null>(null);
	const [submitting, setSubmitting] = useState(false);

	useEffect(() => {
		if (open) {
			setSeats("");
			setError(null);
			setSubmitting(false);
		}
	}, [open]);

	if (!event) return null;

	const submit = async (formEvent: FormEvent) => {
		formEvent.preventDefault();
		const count = Number(seats);
		if (!Number.isInteger(count) || count < 1) {
			setError("Add at least one seat.");
			return;
		}
		setSubmitting(true);
		setError(null);
		try {
			await addSeats(event.id, count);
			onSaved();
			onClose();
		} catch (cause) {
			setError(
				cause instanceof Error
					? cause.message
					: "Couldn't add seats. Please try again.",
			);
		} finally {
			setSubmitting(false);
		}
	};

	return (
		<Dialog
			open={open}
			onClose={onClose}
			labelledBy="add-seats-title"
			width="max-w-sm"
		>
			<DialogHeader
				id="add-seats-title"
				title="Add seats"
				subtitle={`${event.name} · ${formatEventDate(event.starts_at)}`}
			/>
			<form onSubmit={submit} noValidate className="px-6 py-5">
				<div className="flex items-end justify-between gap-4">
					<div className="flex-1">
						<Field
							label="Seats to add"
							htmlFor="add-seats-count"
							hint={`Current capacity: ${event.capacity}`}
						>
							<TextInput
								id="add-seats-count"
								type="number"
								min="1"
								step="1"
								placeholder="e.g. 25"
								value={seats}
								onChange={(e) => setSeats(e.target.value)}
							/>
						</Field>
					</div>
				</div>
				{error ? (
					<div className="mt-4">
						<ErrorPanel message={error} />
					</div>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button type="button" variant="secondary" onClick={onClose}>
						Cancel
					</Button>
					<Button type="submit" disabled={submitting}>
						{submitting ? <Spinner /> : null}
						{submitting ? "Adding…" : "Add seats"}
					</Button>
				</div>
			</form>
		</Dialog>
	);
}
