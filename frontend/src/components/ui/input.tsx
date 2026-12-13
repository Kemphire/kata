import type {
	InputHTMLAttributes,
	ReactNode,
	SelectHTMLAttributes,
} from "react";
import { ChevronDownIcon } from "#/components/icons";
import { cn } from "#/lib/utils";

/**
 * Form primitives on the neobrutalism vocabulary: white panel fill, 2px
 * border, black focus ring. Invalid state speaks with the danger family.
 */

const fieldBase =
	"w-full rounded-base border-2 border-border bg-secondary-background px-3 text-sm font-medium text-foreground placeholder:font-normal placeholder:text-muted-foreground transition-shadow focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:cursor-not-allowed disabled:opacity-50";

export function TextInput({
	invalid = false,
	className = "",
	...props
}: InputHTMLAttributes<HTMLInputElement> & { invalid?: boolean }) {
	return (
		<input
			className={cn(
				fieldBase,
				"h-10",
				invalid && "border-danger focus-visible:ring-danger",
				className,
			)}
			{...props}
		/>
	);
}

export function Select({
	invalid = false,
	className = "",
	...props
}: SelectHTMLAttributes<HTMLSelectElement> & { invalid?: boolean }) {
	return (
		<div className={cn("relative", className)}>
			<select
				className={cn(
					fieldBase,
					"h-10 w-full appearance-none pr-9",
					invalid && "border-danger focus-visible:ring-danger",
				)}
				{...props}
			/>
			<ChevronDownIcon className="pointer-events-none absolute top-1/2 right-3 size-4 -translate-y-1/2 text-muted-foreground" />
		</div>
	);
}

export function Field({
	label,
	hint,
	error,
	htmlFor,
	children,
}: {
	label: string;
	hint?: string;
	error?: string;
	htmlFor: string;
	children: ReactNode;
}) {
	return (
		<div className="flex flex-col gap-1.5">
			<label
				htmlFor={htmlFor}
				className="text-[13px] font-medium text-foreground"
			>
				{label}
			</label>
			{children}
			{error ? (
				<p className="text-xs text-danger-foreground">{error}</p>
			) : hint ? (
				<p className="text-xs text-muted-foreground">{hint}</p>
			) : null}
		</div>
	);
}
