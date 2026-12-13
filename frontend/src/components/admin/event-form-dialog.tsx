import { useForm } from "@tanstack/react-form";
import { useEffect, useMemo } from "react";
import * as v from "valibot";
import { SelectField, StringField } from "#/components/forms/form-fields";
import { Button } from "#/components/ui/button";
import { Dialog, DialogHeader } from "#/components/ui/dialog";
import { ErrorPanel, Spinner } from "#/components/ui/feedback";
import { listAllEvents, suggestEventCode } from "#/lib/events";
import { formatEventDate } from "#/lib/format";
import { queryKeys, useAllEvents, useSaveEvent } from "#/lib/queries";
import { queryClient } from "#/lib/query-client";
import {
	EVENT_CATEGORIES,
	type Event,
	emptyEventFormInput,
	eventCodeSchema,
	eventFormInputFromEvent,
	eventFormSchema,
} from "#/lib/schemas";

/**
 * New/edit event dialog. TanStack Form owns the fields; the event code
 * checks uniqueness with a debounced async validator, and new dialogs
 * auto-fill a suggested free code from the catalog.
 */
export function EventFormDialog({
	event,
	onClose,
}: {
	event: Event | null;
	onClose: () => void;
}) {
	const editing = event !== null;
	const saveMutation = useSaveEvent();

	const form = useForm({
		defaultValues: editing
			? eventFormInputFromEvent(event)
			: emptyEventFormInput,
		onSubmit: async ({ value }) => {
			const parsed = v.safeParse(eventFormSchema, value);
			if (!parsed.success) return;
			try {
				await saveMutation.mutateAsync({ id: event?.id, draft: parsed.output });
				onClose();
			} catch {
				// The failure renders from saveMutation.error below.
			}
		},
	});

	// Suggested next free code, only fetched for new events.
	const suggestionQuery = useAllEvents(!editing);
	const suggestedCode = useMemo(
		() =>
			suggestionQuery.data ? suggestEventCode(suggestionQuery.data) : null,
		[suggestionQuery.data],
	);

	// Auto-fill once the suggestion arrives, if the field is still empty.
	useEffect(() => {
		if (editing || suggestedCode === null) return;
		const meta = form.getFieldMeta("event_code");
		if (!meta?.isTouched && form.getFieldValue("event_code") === "") {
			form.setFieldValue("event_code", String(suggestedCode));
		}
	}, [editing, suggestedCode, form]);

	const fillSuggestedCode = () => {
		if (suggestedCode !== null) {
			form.setFieldValue("event_code", String(suggestedCode));
		}
	};

	// Debounced async check against the full catalog (mirrors the 409 rule).
	const checkEventCodeAvailable = async ({ value }: { value: string }) => {
		const parsed = v.safeParse(eventCodeSchema, value);
		if (!parsed.success) return undefined;
		const catalog = await queryClient.fetchQuery({
			queryKey: queryKeys.allEvents,
			queryFn: ({ signal }) => listAllEvents(signal),
			staleTime: 15_000,
		});
		const taken = catalog.some(
			(other) => other.event_code === parsed.output && other.id !== event?.id,
		);
		if (taken) return `Event code ${parsed.output} is already in use.`;
		return undefined;
	};

	return (
		<Dialog
			open
			onClose={onClose}
			labelledBy="event-form-title"
			width="max-w-lg"
		>
			<DialogHeader
				id="event-form-title"
				title={editing ? "Edit event" : "New event"}
				subtitle={
					editing && event
						? `${event.name} · ${formatEventDate(event.starts_at)}`
						: "Everything here shows up on the public events page."
				}
			/>
			<form
				onSubmit={(formEvent) => {
					formEvent.preventDefault();
					form.handleSubmit();
				}}
				noValidate
				className="px-6 py-5"
			>
				<div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<form.Field
						name="event_code"
						asyncDebounceMs={350}
						validators={{
							onChange: eventFormSchema.entries.event_code,
							onChangeAsync: checkEventCodeAvailable,
						}}
					>
						{(field) => (
							<div>
								<StringField
									label="Event code"
									htmlFor="event-code"
									field={field}
									inputProps={{ type: "number", min: "1" }}
								/>
								{!editing && suggestedCode !== null ? (
									<button
										type="button"
										onClick={fillSuggestedCode}
										className="-mt-1 text-xs text-muted-foreground underline decoration-border underline-offset-2 hover:text-foreground"
									>
										Use suggested free code {suggestedCode}
									</button>
								) : null}
							</div>
						)}
					</form.Field>
					<form.Field name="category">
						{(field) => (
							<SelectField
								label="Category"
								htmlFor="event-category"
								value={field.state.value as string}
								onChange={(value) =>
									field.handleChange(value as typeof field.state.value)
								}
								errors={field.state.meta.errors}
							>
								{EVENT_CATEGORIES.map((category) => (
									<option key={category} value={category}>
										{category.charAt(0).toUpperCase() + category.slice(1)}
									</option>
								))}
							</SelectField>
						)}
					</form.Field>
					<form.Field
						name="name"
						validators={{ onChange: eventFormSchema.entries.name }}
					>
						{(field) => (
							<StringField label="Name" htmlFor="event-name" field={field} />
						)}
					</form.Field>
					<form.Field
						name="venue"
						validators={{ onChange: eventFormSchema.entries.venue }}
					>
						{(field) => (
							<StringField label="Venue" htmlFor="event-venue" field={field} />
						)}
					</form.Field>
					<form.Field
						name="ticket_price"
						validators={{ onChange: eventFormSchema.entries.ticket_price }}
					>
						{(field) => (
							<StringField
								label="Ticket price ($)"
								htmlFor="event-price"
								field={field}
								inputProps={{ type: "number", min: "0.01", step: "0.01" }}
							/>
						)}
					</form.Field>
					<form.Field
						name="capacity"
						validators={{ onChange: eventFormSchema.entries.capacity }}
					>
						{(field) => (
							<StringField
								label="Capacity"
								htmlFor="event-capacity"
								hint={editing ? "Use “Add seats” to increase it." : undefined}
								field={field}
								inputProps={{ type: "number", min: "1" }}
							/>
						)}
					</form.Field>
					<div className="sm:col-span-2">
						<form.Field
							name="starts_at"
							validators={{ onChange: eventFormSchema.entries.starts_at }}
						>
							{(field) => (
								<StringField
									label="Starts at"
									htmlFor="event-starts"
									field={field}
									inputProps={{ type: "datetime-local" }}
								/>
							)}
						</form.Field>
					</div>
				</div>
				{saveMutation.error ? (
					<div className="mt-4">
						<ErrorPanel message={saveMutation.error.message} />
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
									isSubmitting || isValidating || saveMutation.isPending
								}
							>
								{isSubmitting || saveMutation.isPending ? <Spinner /> : null}
								{isSubmitting || saveMutation.isPending
									? "Saving…"
									: editing
										? "Save changes"
										: "Create event"}
							</Button>
						)}
					</form.Subscribe>
				</div>
			</form>
		</Dialog>
	);
}
