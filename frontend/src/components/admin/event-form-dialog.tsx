import { type FormEvent, useEffect, useState } from "react";
import {
	Button,
	Dialog,
	DialogHeader,
	ErrorPanel,
	Field,
	Select,
	Spinner,
	TextInput,
} from "#/components/ui";
import { createEvent, updateEvent } from "#/lib/events";
import {
	formatEventDate,
	fromDateTimeLocalValue,
	toDateTimeLocalValue,
} from "#/lib/format";
import {
	EVENT_CATEGORIES,
	type Event,
	type EventCategory,
	type EventDraft,
} from "#/lib/types";

type FormState = {
	event_code: string;
	name: string;
	category: EventCategory;
	ticket_price: string;
	venue: string;
	starts_at: string;
	capacity: string;
};

const emptyForm: FormState = {
	event_code: "",
	name: "",
	category: "concert",
	ticket_price: "",
	venue: "",
	starts_at: "",
	capacity: "",
};

function formFromEvent(event: Event): FormState {
	return {
		event_code: String(event.event_code),
		name: event.name,
		category: event.category,
		ticket_price: String(event.ticket_price),
		venue: event.venue,
		starts_at: toDateTimeLocalValue(event.starts_at),
		capacity: String(event.capacity),
	};
}

function validate(form: FormState): Partial<Record<keyof FormState, string>> {
	const errors: Partial<Record<keyof FormState, string>> = {};
	if (!form.event_code || !Number.isFinite(Number(form.event_code))) {
		errors.event_code = "A numeric event code is required.";
	}
	if (!form.name.trim()) errors.name = "Give the event a name.";
	if (!form.venue.trim()) errors.venue = "Where does it happen?";
	const price = Number(form.ticket_price);
	if (!form.ticket_price || !Number.isFinite(price) || price <= 0) {
		errors.ticket_price = "Price must be greater than zero.";
	}
	if (!form.starts_at) errors.starts_at = "Pick a date and time.";
	const capacity = Number(form.capacity);
	if (!form.capacity || !Number.isInteger(capacity) || capacity <= 0) {
		errors.capacity = "Capacity must be a whole number above zero.";
	}
	return errors;
}

export function EventFormDialog({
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
	const editing = event !== null;
	const [form, setForm] = useState<FormState>(emptyForm);
	const [errors, setErrors] = useState<
		Partial<Record<keyof FormState, string>>
	>({});
	const [apiError, setApiError] = useState<string | null>(null);
	const [submitting, setSubmitting] = useState(false);

	useEffect(() => {
		if (open) {
			setForm(event ? formFromEvent(event) : emptyForm);
			setErrors({});
			setApiError(null);
			setSubmitting(false);
		}
	}, [open, event]);

	const set = (key: keyof FormState) => (value: string) =>
		setForm((current) => ({ ...current, [key]: value }));

	const submit = async (formEvent: FormEvent) => {
		formEvent.preventDefault();
		const nextErrors = validate(form);
		setErrors(nextErrors);
		if (Object.keys(nextErrors).length > 0) return;
		setSubmitting(true);
		setApiError(null);
		const draft: EventDraft = {
			event_code: Number(form.event_code),
			name: form.name.trim(),
			category: form.category,
			ticket_price: Number(form.ticket_price),
			venue: form.venue.trim(),
			starts_at: fromDateTimeLocalValue(form.starts_at),
			capacity: Number(form.capacity),
		};
		try {
			if (editing && event) {
				await updateEvent(event.id, draft);
			} else {
				await createEvent(draft);
			}
			onSaved();
			onClose();
		} catch (cause) {
			setApiError(
				cause instanceof Error
					? cause.message
					: "Couldn't save the event. Please try again.",
			);
		} finally {
			setSubmitting(false);
		}
	};

	return (
		<Dialog
			open={open}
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
			<form onSubmit={submit} noValidate className="px-6 py-5">
				<div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
					<Field
						label="Event code"
						htmlFor="event-code"
						error={errors.event_code}
					>
						<TextInput
							id="event-code"
							type="number"
							value={form.event_code}
							onChange={(e) => set("event_code")(e.target.value)}
							invalid={Boolean(errors.event_code)}
						/>
					</Field>
					<Field label="Category" htmlFor="event-category">
						<Select
							id="event-category"
							value={form.category}
							onChange={(e) => set("category")(e.target.value)}
						>
							{EVENT_CATEGORIES.map((category) => (
								<option key={category} value={category}>
									{category.charAt(0).toUpperCase() + category.slice(1)}
								</option>
							))}
						</Select>
					</Field>
					<Field label="Name" htmlFor="event-name" error={errors.name}>
						<TextInput
							id="event-name"
							value={form.name}
							onChange={(e) => set("name")(e.target.value)}
							invalid={Boolean(errors.name)}
						/>
					</Field>
					<Field label="Venue" htmlFor="event-venue" error={errors.venue}>
						<TextInput
							id="event-venue"
							value={form.venue}
							onChange={(e) => set("venue")(e.target.value)}
							invalid={Boolean(errors.venue)}
						/>
					</Field>
					<Field
						label="Ticket price ($)"
						htmlFor="event-price"
						error={errors.ticket_price}
					>
						<TextInput
							id="event-price"
							type="number"
							min="0.01"
							step="0.01"
							value={form.ticket_price}
							onChange={(e) => set("ticket_price")(e.target.value)}
							invalid={Boolean(errors.ticket_price)}
						/>
					</Field>
					<Field
						label="Capacity"
						htmlFor="event-capacity"
						error={errors.capacity}
						hint={editing ? "Use “Add seats” to increase it." : undefined}
					>
						<TextInput
							id="event-capacity"
							type="number"
							min="1"
							value={form.capacity}
							onChange={(e) => set("capacity")(e.target.value)}
							invalid={Boolean(errors.capacity)}
						/>
					</Field>
					<div className="sm:col-span-2">
						<Field
							label="Starts at"
							htmlFor="event-starts"
							error={errors.starts_at}
						>
							<TextInput
								id="event-starts"
								type="datetime-local"
								value={form.starts_at}
								onChange={(e) => set("starts_at")(e.target.value)}
								invalid={Boolean(errors.starts_at)}
							/>
						</Field>
					</div>
				</div>
				{apiError ? (
					<div className="mt-4">
						<ErrorPanel message={apiError} />
					</div>
				) : null}
				<div className="mt-5 flex justify-end gap-2">
					<Button type="button" variant="secondary" onClick={onClose}>
						Cancel
					</Button>
					<Button type="submit" disabled={submitting}>
						{submitting ? <Spinner /> : null}
						{submitting ? "Saving…" : editing ? "Save changes" : "Create event"}
					</Button>
				</div>
			</form>
		</Dialog>
	);
}
