import type { ButtonHTMLAttributes } from "react";
import { cn } from "#/lib/utils";

/**
 * Square icon-only button for dense controls (table rows, dialogs).
 * Renders a real button; pass `disabled` rather than omitting it.
 */
export function IconButton({
	label,
	className,
	variant = "neutral",
	...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
	label: string;
	variant?: "neutral" | "danger";
}) {
	return (
		<button
			type="button"
			aria-label={label}
			title={label}
			className={cn(
				"inline-flex size-8 shrink-0 items-center justify-center rounded-base border-2 text-muted-foreground transition-colors hover:bg-background hover:text-foreground focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:pointer-events-none disabled:opacity-50 [&_svg]:size-4",
				variant === "danger"
					? "border-transparent hover:border-danger hover:bg-danger-soft hover:text-danger-foreground"
					: "border-transparent hover:border-border",
				className,
			)}
			{...props}
		/>
	);
}
