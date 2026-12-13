import { Link } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { TicketIcon } from "#/components/icons";

/**
 * The calm violet gate: deep violet field, one white card, product wordmark.
 * Shared by sign-in and registration.
 */
export function AuthGate({
	title,
	subtitle,
	footer,
	children,
}: {
	title: string;
	subtitle: string;
	footer: ReactNode;
	children: ReactNode;
}) {
	return (
		<div className="on-shell flex min-h-screen flex-col items-center justify-center bg-shell-950 px-4 py-12">
			<div
				aria-hidden
				className="pointer-events-none fixed inset-0"
				style={{
					background:
						"radial-gradient(48rem 24rem at 50% -10%, oklch(0.38 0.075 296 / 0.9), transparent 70%)",
				}}
			/>
			<div className="rise-in relative w-full max-w-sm">
				<Link to="/" className="mb-6 flex items-center justify-center gap-2.5">
					<span className="flex size-9 items-center justify-center rounded-[var(--radius-control)] bg-accent-600 text-white">
						<TicketIcon className="size-5" />
					</span>
					<span className="text-lg font-semibold tracking-[-0.01em] text-shell-100">
						Kata
					</span>
				</Link>
				<div className="rounded-xl bg-card px-6 py-7 shadow-[var(--shadow-pop)] sm:px-8">
					<h1 className="text-lg font-semibold tracking-[-0.01em] text-ink">
						{title}
					</h1>
					<p className="mt-1 text-sm text-ink-mute">{subtitle}</p>
					<div className="mt-6 flex flex-col gap-4">{children}</div>
				</div>
				<div className="mt-5 text-center text-sm text-shell-300">{footer}</div>
			</div>
		</div>
	);
}
