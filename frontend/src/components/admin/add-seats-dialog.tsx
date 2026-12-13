import { useForm } from "@tanstack/react-form";
import * as v from "valibot";
import { StringField } from "#/components/forms/form-fields";
import { Button } from "#/components/ui/button";
import { Dialog, DialogHeader } from "#/components/ui/dialog";
import { ErrorPanel, Spinner } from "#/components/ui/feedback";
import { formatEventDate } from "#/lib/format";
import { useAddSeats } from "#/lib/queries";
import { addSeatsFormSchema, type Event } from "#/lib/schemas";

/**
 * Add seats to an event. The form's single field validates through the
 * valibot seats schema; the mutation owns submitting + error state.
 */
export function AddSeatsDialog({
	event,
	onClose,
}: {
	event: Event;
	onClose: () => void;
}) {
	const addSeatsMutation = useAddSeats();

	const form = useForm({
		defaultValues: { seats: "" },
		onSubmit: async ({ value }) => {
			const parsed = v.safeParse(addSeatsFormSchema, value);
			if (!parsed.success) return;
			try {
				await addSeatsMutation.mutateAsync({
					id: event.id,
					seats: parsed.output.seats,
				});
				onClose();
			} catch {
				// The failure renders from addSeatsMutation.error below.
			}
		},
	});

	return (
		<Dialog
			open
			onClose={onClose}
			labelledBy="add-seats-title"
			width="max-w-sm"
		>
			<DialogHeader
				id="add-seats-title"
				title="Add seats"
				subtitle={`${event.name} · ${formatEventDate(event.starts_at)}`}
			/>
			<form
				onSubmit={(formEvent) => {
					formEvent.preventDefault();
					form.handleSubmit();
				}}
				noValidate
				className="px-6 py-5"
			>
				<form.Field
					name="seats"
					validators={{ onChange: addSeatsFormSchema.entries.seats }}
				>
					{(field) => (
						<StringField
							label="Seats to add"
							htmlFor="add-seats-count"
							hint={`Current capacity: ${event.capacity}`}
							field={field}
							inputProps={{
								type: "number",
								min: "1",
								step: "1",
								placeholder: "e.g. 25",
							}}
						/>
					)}
				</form.Field>
				{addSeatsMutation.error ? (
					<div className="mt-4">
						<ErrorPanel message={addSeatsMutation.error.message} />
					</div>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button type="button" variant="secondary" onClick={onClose}>
						Cancel
					</Button>
					<form.Subscribe
						selector={(state) =>
							[state.isSubmitting, state.isValidating] as const
						}
					>
						{([isSubmitting, isValidating]) => (
							<Button
								type="submit"
								disabled={
									isSubmitting || isValidating || addSeatsMutation.isPending
								}
							>
								{isSubmitting || addSeatsMutation.isPending ? (
									<Spinner />
								) : null}
								{isSubmitting || addSeatsMutation.isPending
									? "Adding…"
									: "Add seats"}
							</Button>
						)}
					</form.Subscribe>
				</div>
			</form>
		</Dialog>
	);
}
