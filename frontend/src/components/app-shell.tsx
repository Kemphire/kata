import { Link, useRouter } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { MoonIcon, SignOutIcon, SunIcon, TicketIcon } from "#/components/icons";
import { clearSession, isAdmin, type Session } from "#/lib/auth";
import { useTheme } from "#/lib/theme";
import { useSession } from "#/lib/use-session";

/**
 * The shell: a chunky fixed sidebar on desktop and a sticky top bar on
 * phones — flat panels, 2px borders, no floating layers. Content sits in
 * normal flow beneath both, so there is no spacer arithmetic anywhere.
 */
export function AppShell({ children }: { children: ReactNode }) {
	const session = useSession();
	const admin = isAdmin(session);
	return (
		<div className="min-h-screen lg:pl-64">
			{session ? (
				<>
					{/* Desktop sidebar */}
					<aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r-2 border-border bg-secondary-background lg:flex">
						<div className="px-4 py-5">
							<Wordmark />
						</div>
						<nav
							aria-label="Primary"
							className="flex flex-1 flex-col gap-1.5 px-4"
						>
							{navItems(admin).map((item) => (
								<NavLink key={item.to} {...item} />
							))}
						</nav>
						<div className="border-t-2 border-border px-4 py-4">
							<Identity session={session} />
						</div>
					</aside>

					{/* Phone top bar */}
					<header className="sticky top-0 z-40 flex flex-col border-b-2 border-border bg-secondary-background lg:hidden">
						<div className="flex items-center justify-between px-4 pt-3">
							<Wordmark />
							<div className="flex items-center gap-1">
								<ThemeToggle />
								<SignOutButton />
							</div>
						</div>
						<nav
							aria-label="Primary"
							className="mt-3 flex items-center gap-1.5 px-3 pb-2"
						>
							{navItems(admin).map((item) => (
								<NavLink key={item.to} {...item} />
							))}
						</nav>
					</header>
				</>
			) : null}
			<main className="mx-auto w-full max-w-5xl px-4 pt-6 pb-16 sm:px-6">
				{children}
			</main>
		</div>
	);
}

function Wordmark() {
	return (
		<Link
			to="/"
			className="flex items-center gap-2.5"
			activeOptions={{ exact: true }}
		>
			<span className="flex size-8 items-center justify-center rounded-base border-2 border-border bg-main text-main-foreground shadow-shadow">
				<TicketIcon className="size-[18px]" />
			</span>
			<span className="font-heading text-lg tracking-tight text-foreground">
				Kata
			</span>
		</Link>
	);
}

function ThemeToggle() {
	const { theme, toggle } = useTheme();
	return (
		<button
			type="button"
			onClick={toggle}
			aria-label={
				theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
			}
			title={
				theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
			}
			className="flex size-8 items-center justify-center rounded-base border-2 border-transparent text-muted-foreground transition-colors hover:border-border hover:bg-background hover:text-foreground focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring"
		>
			{theme === "dark" ? <SunIcon /> : <MoonIcon />}
		</button>
	);
}

function SignOutButton() {
	const router = useRouter();
	const signOut = () => {
		clearSession();
		router.navigate({ to: "/login", search: {} });
	};
	return (
		<button
			type="button"
			onClick={signOut}
			aria-label="Sign out"
			title="Sign out"
			className="flex size-8 items-center justify-center rounded-base border-2 border-transparent text-muted-foreground transition-colors hover:border-border hover:bg-background hover:text-foreground focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring"
		>
			<SignOutIcon />
		</button>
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

function NavLink({ to, label, exact }: NavItem) {
	return (
		<Link
			to={to}
			activeOptions={{ exact: exact ?? false }}
			className="nav-item rounded-base border-2 border-transparent px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:border-border hover:bg-background hover:text-foreground focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring"
		>
			{label}
		</Link>
	);
}

function Identity({ session }: { session: Session }) {
	const initial = session.claims.name.trim().charAt(0).toUpperCase() || "?";
	return (
		<div className="flex items-center gap-3">
			<span
				aria-hidden
				className="flex size-9 shrink-0 items-center justify-center rounded-base border-2 border-border bg-background text-sm font-heading text-foreground"
			>
				{initial}
			</span>
			<div className="min-w-0 flex-1">
				<p className="truncate text-sm font-medium text-foreground">
					{session.claims.name}
				</p>
				<p className="truncate text-xs text-muted-foreground">
					{session.claims.email}
				</p>
			</div>
			<SignOutButton />
			<ThemeToggle />
		</div>
	);
}
