import { Dialog as DialogPrimitive } from "@base-ui/react/dialog";
import type { ReactNode } from "react";
import { CloseIcon } from "#/components/icons";
import { IconButton } from "#/components/ui/icon-button";
import { cn } from "#/lib/utils";

/**
 * Dialog on Base UI primitives (the neobrutalism dialog's engine), wrapped
 * to Kata's open/onClose API. Content is a bordered panel with the small
 * hard shadow; Base UI owns focus trapping, scroll lock, and Escape.
 */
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
	width?: "max-w-sm" | "max-w-md" | "max-w-lg";
}) {
	if (!open) return null;

	const paneWidth =
		width === "max-w-lg"
			? "sm:max-w-lg"
			: width === "max-w-md"
				? "sm:max-w-md"
				: "sm:max-w-sm";

	return (
		<DialogPrimitive.Root
			open={open}
			onOpenChange={(nextOpen: boolean) => {
				if (!nextOpen) onClose();
			}}
		>
			<DialogPrimitive.Portal>
				<DialogPrimitive.Backdrop className="fade-in fixed inset-0 z-50 bg-overlay" />
				<DialogPrimitive.Popup
					aria-labelledby={labelledBy}
					className={cn(
						"dialog-in fixed top-1/2 left-1/2 z-50 w-[calc(100vw_-_2rem)] -translate-x-1/2 -translate-y-1/2 rounded-base border-2 border-border bg-secondary-background shadow-shadow outline-none",
						paneWidth,
					)}
				>
					<IconButton
						label="Close"
						variant="neutral"
						onClick={onClose}
						className="absolute top-3 right-3"
					>
						<CloseIcon />
					</IconButton>
					{children}
				</DialogPrimitive.Popup>
			</DialogPrimitive.Portal>
		</DialogPrimitive.Root>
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
		<div className="border-b-2 border-border px-6 pt-5 pr-12 pb-4">
			<h2 id={id} className="text-base font-heading text-foreground">
				{title}
			</h2>
			{subtitle ? (
				<p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
			) : null}
		</div>
	);
}
