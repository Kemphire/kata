import type { ReactNode } from "react";
import { MinusIcon, PlusIcon } from "#/components/icons";
import { cn } from "#/lib/utils";

/**
 * Badge on the neobrutalism vocabulary: bordered, squared off, muted fills.
 * Danger tint speaks for the danger family only.
 */
export function Badge({
	children,
	tone = "muted",
	className = "",
}: {
	children: ReactNode;
	tone?: "tint" | "muted" | "outline" | "danger";
	className?: string;
}) {
	const tones = {
		tint: "bg-main text-main-foreground",
		muted: "bg-background text-muted-foreground",
		outline: "bg-secondary-background text-foreground",
		danger: "bg-danger-soft text-danger-foreground",
	} as const;
	return (
		<span
			className={cn(
				"inline-flex items-center gap-1.5 rounded-base border-2 border-border px-2 py-0.5 text-xs font-medium whitespace-nowrap",
				tones[tone],
				className,
			)}
		>
			{children}
		</span>
	);
}

/** Loading skeleton: bordered panel pulse, no colored shimmer. */
export function Skeleton({ className = "" }: { className?: string }) {
	return (
		<div
			aria-hidden
			className={cn(
				"animate-pulse rounded-base border-2 border-border bg-background",
				className,
			)}
		/>
	);
}

/** Ticket-count stepper in the app's control language. */
export function Stepper({
	value,
	min,
	max,
	onChange,
	disabled = false,
	label,
}: {
	value: number;
	min: number;
	max: number;
	onChange: (next: number) => void;
	disabled?: boolean;
	label: string;
}) {
	const pressButton =
		"flex h-10 w-10 items-center justify-center text-foreground transition-colors hover:bg-background disabled:opacity-40 disabled:pointer-events-none focus-visible:outline-hidden focus-visible:z-10 focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring";
	return (
		<div className="inline-flex items-center rounded-base border-2 border-border bg-secondary-background shadow-shadow">
			<button
				type="button"
				aria-label="Fewer tickets"
				disabled={disabled || value <= min}
				onClick={() => onChange(value - 1)}
				className={`${pressButton} rounded-l-base`}
			>
				<MinusIcon />
			</button>
			<input
				aria-label={label}
				type="text"
				inputMode="numeric"
				value={value}
				disabled={disabled}
				onChange={(event) => {
					const next = Number(event.target.value.replace(/\D/g, ""));
					if (Number.isFinite(next)) {
						onChange(Math.max(min, Math.min(max, next || min)));
					}
				}}
				className="tnum h-10 w-12 border-x-2 border-border bg-transparent text-center text-sm font-medium text-foreground outline-none disabled:opacity-50"
			/>
			<button
				type="button"
				aria-label="More tickets"
				disabled={disabled || value >= max}
				onClick={() => onChange(value + 1)}
				className={`${pressButton} rounded-r-base`}
			>
				<PlusIcon />
			</button>
		</div>
	);
}
