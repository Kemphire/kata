import {
	type ButtonHTMLAttributes,
	type InputHTMLAttributes,
	type ReactNode,
	type SelectHTMLAttributes,
	useEffect,
	useRef,
} from "react";
import { createPortal } from "react-dom";
import {
	AlertIcon,
	ChevronDownIcon,
	CloseIcon,
	MinusIcon,
	PlusIcon,
} from "#/components/icons";

/* ---------------------------------------------------------------- Button */

type ButtonVariant =
	| "primary"
	| "secondary"
	| "ghost"
	| "danger"
	| "danger-solid"
	| "on-shell";

const buttonBase =
	"inline-flex items-center justify-center gap-2 rounded-[var(--radius-control)] font-medium transition-colors duration-150 disabled:pointer-events-none disabled:opacity-45";

const buttonVariants: Record<ButtonVariant, string> = {
	primary:
		"bg-accent-600 text-white shadow-[var(--shadow-card)] hover:bg-accent-700 active:bg-accent-800",
	secondary:
		"bg-card text-accent-800 border border-line-strong hover:bg-accent-50 hover:border-accent-300",
	ghost: "text-accent-800 hover:bg-accent-100 active:bg-accent-200",
	danger:
		"bg-card text-danger-700 border border-line-strong hover:bg-danger-100 hover:border-danger-600/40",
	"danger-solid": "bg-danger-600 text-white hover:bg-danger-700",
	"on-shell": "bg-shell-800 text-shell-100 hover:bg-shell-700",
};

export function Button({
	variant = "primary",
	size = "md",
	className = "",
	...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
	variant?: ButtonVariant;
	size?: "sm" | "md" | "lg";
}) {
	const sizes = {
		sm: "h-8 px-3 text-[13px]",
		md: "h-10 px-4 text-sm",
		lg: "h-11 px-5 text-sm",
	} as const;
	return (
		<button
			className={`${buttonBase} ${buttonVariants[variant]} ${sizes[size]} ${className}`}
			{...props}
		/>
	);
}

export function IconButton({
	label,
	className = "",
	...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { label: string }) {
	return (
		<button
			type="button"
			aria-label={label}
			title={label}
			className={`inline-flex size-8 shrink-0 items-center justify-center rounded-[var(--radius-control)] text-ink-mute transition-colors hover:bg-accent-100 hover:text-accent-800 ${className}`}
			{...props}
		/>
	);
}

/* ----------------------------------------------------------------- Field */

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
				className="text-[13px] font-medium text-ink-soft"
			>
				{label}
			</label>
			{children}
			{error ? (
				<p className="text-xs text-danger-700">{error}</p>
			) : hint ? (
				<p className="text-xs text-ink-faint">{hint}</p>
			) : null}
		</div>
	);
}

const inputBase =
	"w-full rounded-[var(--radius-control)] border border-line-strong bg-card px-3 text-sm text-ink placeholder:text-ink-faint transition-colors hover:border-accent-300 focus:border-accent-500 focus:outline-none disabled:bg-canvas-deep disabled:text-ink-faint";

export function TextInput({
	invalid = false,
	className = "",
	...props
}: InputHTMLAttributes<HTMLInputElement> & { invalid?: boolean }) {
	return (
		<input
			className={`${inputBase} h-10 ${invalid ? "border-danger-600 focus:border-danger-600" : ""} ${className}`}
			{...props}
		/>
	);
}

export function Select({
	className = "",
	invalid = false,
	...props
}: SelectHTMLAttributes<HTMLSelectElement> & { invalid?: boolean }) {
	return (
		<div className="relative">
			<select
				className={`${inputBase} h-10 appearance-none pr-9 ${invalid ? "border-danger-600" : ""} ${className}`}
				{...props}
			/>
			<ChevronDownIcon className="pointer-events-none absolute right-3 top-1/2 size-4 -translate-y-1/2 text-ink-faint" />
		</div>
	);
}

/* ----------------------------------------------------------------- Badge */

export function Badge({
	children,
	tone = "tint",
	className = "",
}: {
	children: ReactNode;
	tone?: "tint" | "muted" | "outline" | "danger";
	className?: string;
}) {
	const tones = {
		tint: "bg-accent-100 text-accent-800",
		muted: "bg-canvas-deep text-ink-mute",
		outline: "border border-line-strong text-ink-soft bg-card",
		danger: "bg-danger-100 text-danger-700",
	} as const;
	return (
		<span
			className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium ${tones[tone]} ${className}`}
		>
			{children}
		</span>
	);
}

/* ---------------------------------------------------------------- Dialog */

export function Dialog({
	open,
	onClose,
	labelledBy,
	children,
	width = "max-w-md",
}: {
	open: boolean;
	onClose: () => void;
	labelledBy: string;
	children: ReactNode;
	width?: string;
}) {
	const panelRef = useRef<HTMLDivElement>(null);

	useEffect(() => {
		if (!open) return;
		const previous = document.activeElement as HTMLElement | null;
		document.body.style.overflow = "hidden";
		const focusable = panelRef.current?.querySelector<HTMLElement>(
			"input, select, button, [tabindex]:not([tabindex='-1'])",
		);
		focusable?.focus();
		const onKey = (event: KeyboardEvent) => {
			if (event.key === "Escape") onClose();
		};
		window.addEventListener("keydown", onKey);
		return () => {
			document.body.style.overflow = "";
			window.removeEventListener("keydown", onKey);
			previous?.focus();
		};
	}, [open, onClose]);

	if (!open) return null;

	// Portal to <body>: rows animate with a retained transform, which would
	// otherwise turn this fixed-position overlay into a positioned child.
	return createPortal(
		<div className="fixed inset-0 z-50 flex items-end justify-center p-4 sm:items-center">
			<div
				className="fade-in absolute inset-0 bg-shell-950/45"
				onClick={onClose}
				aria-hidden
			/>
			<div
				ref={panelRef}
				role="dialog"
				aria-modal="true"
				aria-labelledby={labelledBy}
				className={`dialog-in relative w-full ${width} rounded-xl bg-card shadow-[var(--shadow-pop)]`}
			>
				<IconButton
					label="Close"
					onClick={onClose}
					className="absolute right-3 top-3"
				>
					<CloseIcon />
				</IconButton>
				{children}
			</div>
		</div>,
		document.body,
	);
}

export function DialogHeader({
	id,
	title,
	subtitle,
}: {
	id: string;
	title: string;
	subtitle?: ReactNode;
}) {
	return (
		<div className="border-b border-line px-6 pb-4 pt-5 pr-12">
			<h2
				id={id}
				className="text-base font-semibold tracking-[-0.01em] text-ink"
			>
				{title}
			</h2>
			{subtitle ? (
				<p className="mt-1 text-sm text-ink-mute">{subtitle}</p>
			) : null}
		</div>
	);
}

/* ------------------------------------------------------- Status helpers */

export function Spinner({ className = "" }: { className?: string }) {
	// Decorative: surrounding button copy carries the loading state.
	return (
		<span
			aria-hidden
			className={`spin inline-block size-4 rounded-full border-2 border-accent-300 border-t-accent-700 ${className}`}
		/>
	);
}

export function EmptyState({
	title,
	detail,
	action,
}: {
	title: string;
	detail: string;
	action?: ReactNode;
}) {
	return (
		<div className="rise-in flex flex-col items-center gap-2 rounded-xl border border-dashed border-line-strong bg-card/60 px-6 py-14 text-center">
			<h3 className="text-sm font-semibold text-ink">{title}</h3>
			<p className="max-w-sm text-sm text-ink-mute">{detail}</p>
			{action ? <div className="mt-3">{action}</div> : null}
		</div>
	);
}

export function ErrorPanel({
	message,
	onRetry,
}: {
	message: string;
	onRetry?: () => void;
}) {
	return (
		<div className="flex items-center justify-between gap-4 rounded-xl border border-danger-600/25 bg-danger-100/60 px-4 py-3">
			<p className="flex items-center gap-2 text-sm text-danger-700">
				<AlertIcon className="size-4 shrink-0" />
				{message}
			</p>
			{onRetry ? (
				<Button variant="danger" size="sm" onClick={onRetry}>
					Try again
				</Button>
			) : null}
		</div>
	);
}

/* --------------------------------------------------------------- Stepper */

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
	return (
		<div className="inline-flex items-center rounded-[var(--radius-control)] border border-line-strong bg-card">
			<button
				type="button"
				aria-label="Fewer tickets"
				disabled={disabled || value <= min}
				onClick={() => onChange(value - 1)}
				className="flex h-10 w-10 items-center justify-center rounded-l-[var(--radius-control)] text-ink-soft transition-colors hover:bg-accent-50 disabled:opacity-35"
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
				className="tnum h-10 w-12 border-x border-line bg-transparent text-center text-sm font-semibold text-ink outline-none"
			/>
			<button
				type="button"
				aria-label="More tickets"
				disabled={disabled || value >= max}
				onClick={() => onChange(value + 1)}
				className="flex h-10 w-10 items-center justify-center rounded-r-[var(--radius-control)] text-ink-soft transition-colors hover:bg-accent-50 disabled:opacity-35"
			>
				<PlusIcon />
			</button>
		</div>
	);
}
