import type { ReactNode } from "react";
import { Button } from "#/components/ui/button";

/** Spinner keyed to the palette; decorative, surrounding copy carries state. */
export function Spinner({ className = "" }: { className?: string }) {
	return (
		<span
			aria-hidden
			className={`spin inline-block size-4 rounded-full border-2 border-current border-t-transparent opacity-60 ${className}`}
		/>
	);
}

/** Empty state: a bordered panel so it reads as a real slot, not a void. */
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
		<div className="rise-in flex flex-col items-center gap-2 rounded-base border-2 border-border bg-secondary-background px-6 py-14 text-center shadow-shadow">
			<h3 className="text-sm font-medium text-foreground">{title}</h3>
			<p className="max-w-sm text-sm text-muted-foreground">{detail}</p>
			{action ? <div className="mt-3">{action}</div> : null}
		</div>
	);
}

/** Inline error with recovery; names the problem and the way out. */
export function ErrorPanel({
	message,
	onRetry,
}: {
	message: string;
	onRetry?: () => void;
}) {
	return (
		<div className="flex items-center justify-between gap-4 rounded-base border-2 border-danger bg-danger-soft px-4 py-3">
			<p className="flex items-center gap-2 text-sm text-danger-foreground">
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
