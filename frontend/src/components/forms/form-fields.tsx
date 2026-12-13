import type {
	InputHTMLAttributes,
	ReactNode,
	SelectHTMLAttributes,
} from "react";
import { Field, Select, TextInput } from "#/components/ui/input";

/**
 * Thin bindings between TanStack Form fields and the app's input primitives.
 * Forms stay declarative: `<form.Field name=…>{(field) => <StringField … />}</form.Field>`.
 */

/** TanStack Form field shape this module binds to (value is always a string). */
export type StringFieldApi = {
	name: string;
	state: {
		value: string;
		meta: { errors: readonly unknown[] };
	};
	handleChange: (value: string) => void;
	handleBlur: () => void;
};

/** First human-readable message from a field's error list. */
export function errorText(errors: readonly unknown[]): string | undefined {
	for (const error of errors) {
		if (typeof error === "string") return error;
		if (typeof error === "object" && error !== null && "message" in error) {
			const message = (error as { message: unknown }).message;
			if (typeof message === "string") return message;
		}
	}
	return undefined;
}

export function StringField({
	label,
	htmlFor,
	hint,
	field,
	inputProps,
}: {
	label: string;
	htmlFor: string;
	hint?: string;
	field: StringFieldApi;
	inputProps?: InputHTMLAttributes<HTMLInputElement>;
}) {
	const errors = field.state.meta.errors;
	return (
		<Field
			label={label}
			htmlFor={htmlFor}
			error={errorText(errors)}
			hint={hint}
		>
			<TextInput
				id={htmlFor}
				value={field.state.value}
				onChange={(event) => field.handleChange(event.target.value)}
				onBlur={field.handleBlur}
				invalid={errors.length > 0}
				{...inputProps}
			/>
		</Field>
	);
}

export function SelectField({
	label,
	htmlFor,
	hint,
	value,
	onChange,
	errors,
	selectProps,
	children,
}: {
	label: string;
	htmlFor: string;
	hint?: string;
	value: string;
	onChange: (value: string) => void;
	errors: readonly unknown[];
	selectProps?: SelectHTMLAttributes<HTMLSelectElement>;
	children: ReactNode;
}) {
	return (
		<Field
			label={label}
			htmlFor={htmlFor}
			error={errorText(errors)}
			hint={hint}
		>
			<Select
				id={htmlFor}
				value={value}
				onChange={(event) => onChange(event.target.value)}
				invalid={errors.length > 0}
				{...selectProps}
			>
				{children}
			</Select>
		</Field>
	);
}
