import { Link, useRouter } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { SignOutIcon, TicketIcon } from "#/components/icons";
import { clearSession, isAdmin, type Session } from "#/lib/auth";
import { useSession } from "#/lib/use-session";

function Wordmark({ onShell = true }: { onShell?: boolean }) {
	return (
		<Link
			to="/"
			className="flex items-center gap-2.5"
			activeOptions={{ exact: true }}
		>
			<span
				className={`flex size-8 items-center justify-center rounded-[var(--radius-control)] ${onShell ? "bg-accent-600 text-white" : "bg-accent-600 text-white"}`}
			>
				<TicketIcon className="size-[18px]" />
			</span>
			<span
				className={`text-[17px] font-semibold tracking-[-0.01em] ${onShell ? "text-shell-100" : "text-ink"}`}
			>
				Kata
			</span>
		</Link>
	);
}

type NavItem = {
	to: "/" | "/bookings" | "/admin/events";
	label: string;
	exact?: boolean;
};

const navItems = (admin: boolean): NavItem[] => {
	const items: NavItem[] = [
		{ to: "/", label: "Events", exact: true },
		{ to: "/bookings", label: "My Bookings" },
	];
	if (admin) items.push({ to: "/admin/events", label: "Admin" });
	return items;
};

function RailNav({ admin }: { admin: boolean }) {
	return (
		<nav aria-label="Primary" className="flex flex-col gap-1">
			{navItems(admin).map((item) => (
				<Link
					key={item.to}
					to={item.to}
					activeOptions={{ exact: item.exact ?? false }}
					activeProps={{
						className: "bg-accent-600 text-white",
					}}
					className="rounded-[var(--radius-control)] px-3 py-2 text-sm font-medium text-shell-200 transition-colors hover:bg-shell-800 hover:text-shell-100"
				>
					{item.label}
				</Link>
			))}
		</nav>
	);
}

function Identity({ session }: { session: Session }) {
	const router = useRouter();
	const signOut = () => {
		clearSession();
		router.navigate({ to: "/login", search: {} });
	};
	const initial = session.claims.name.trim().charAt(0).toUpperCase() || "?";
	return (
		<div className="border-t border-shell-800 pt-4">
			<div className="flex items-center gap-3">
				<span
					aria-hidden
					className="flex size-9 shrink-0 items-center justify-center rounded-full bg-shell-700 text-sm font-semibold text-shell-100"
				>
					{initial}
				</span>
				<div className="min-w-0 flex-1">
					<p className="truncate text-sm font-medium text-shell-100">
						{session.claims.name}
					</p>
					<p className="truncate text-xs text-shell-300">
						{session.claims.email}
					</p>
				</div>
				<button
					type="button"
					onClick={signOut}
					aria-label="Sign out"
					title="Sign out"
					className="flex size-8 items-center justify-center rounded-[var(--radius-control)] text-shell-300 transition-colors hover:bg-shell-800 hover:text-shell-100"
				>
					<SignOutIcon />
				</button>
			</div>
		</div>
	);
}

function MobileTopBar({
	session,
	admin,
}: {
	session: Session;
	admin: boolean;
}) {
	const router = useRouter();
	const signOut = () => {
		clearSession();
		router.navigate({ to: "/login", search: {} });
	};
	return (
		<header className="on-shell sticky top-0 z-40 bg-shell-900 lg:hidden">
			<div className="flex items-center justify-between px-4 pt-3">
				<Wordmark />
				<div className="flex items-center gap-2">
					<span className="max-w-[14ch] truncate text-xs text-shell-300">
						{session.claims.name}
					</span>
					<button
						type="button"
						onClick={signOut}
						aria-label="Sign out"
						className="flex size-8 items-center justify-center rounded-[var(--radius-control)] text-shell-300 hover:bg-shell-800 hover:text-shell-100"
					>
						<SignOutIcon />
					</button>
				</div>
			</div>
			<nav
				aria-label="Primary"
				className="mt-3 flex items-center gap-1 px-3 pb-2"
			>
				{navItems(admin).map((item) => (
					<Link
						key={item.to}
						to={item.to}
						activeOptions={{ exact: item.exact ?? false }}
						activeProps={{
							className: "bg-accent-600 text-white",
						}}
						className="rounded-full px-3 py-1.5 text-[13px] font-medium text-shell-200 hover:bg-shell-800 hover:text-shell-100"
					>
						{item.label}
					</Link>
				))}
			</nav>
		</header>
	);
}

/**
 * The world's shell: deep violet rail on desktop, violet top bar on phones,
 * lavender workspace beside it.
 */
export function AppShell({ children }: { children: ReactNode }) {
	const session = useSession();
	const admin = isAdmin(session);
	return (
		<div className="min-h-screen bg-canvas lg:pl-64">
			{/* Desktop rail */}
			<aside className="on-shell fixed inset-y-0 left-0 z-40 hidden w-64 flex-col bg-shell-900 px-4 py-6 lg:flex">
				<div className="px-1">
					<Wordmark />
				</div>
				<div className="mt-8 flex-1">
					<RailNav admin={admin} />
				</div>
				{session ? <Identity session={session} /> : null}
			</aside>
			{/* Phone top bar */}
			{session ? <MobileTopBar session={session} admin={admin} /> : null}
			<main className="mx-auto w-full max-w-5xl px-4 pb-16 pt-6 sm:px-6 lg:pt-10">
				{children}
			</main>
		</div>
	);
}
