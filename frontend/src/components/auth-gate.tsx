import { Link } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { TicketIcon } from "#/components/icons";

/**
 * The gate: one bordered panel on a quiet dot-grid stage. No blur, no
 * floating layers — the panel's hard shadow carries all the depth.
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
		<div className="dot-grid flex min-h-screen flex-col items-center justify-center px-4 py-12">
			<Link
				to="/"
				className="mb-6 flex items-center gap-2.5"
				activeOptions={{ exact: true }}
			>
				<span className="flex size-9 items-center justify-center rounded-base border-2 border-border bg-main text-main-foreground shadow-shadow">
					<TicketIcon className="size-5" />
				</span>
				<span className="font-heading text-xl tracking-tight text-foreground">
					Kata
				</span>
			</Link>
			<div className="rise-in w-[min(100vw_-_2rem,24rem)] rounded-base border-2 border-border bg-secondary-background px-6 py-7 shadow-shadow sm:px-8">
				<h1 className="text-xl">{title}</h1>
				<p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
				<div className="mt-6 flex flex-col gap-4">{children}</div>
				<div className="mt-5 text-center text-sm text-muted-foreground">
					{footer}
				</div>
			</div>
		</div>
	);
}
