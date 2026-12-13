import {
	createFileRoute,
	Link,
	Outlet,
	redirect,
} from "@tanstack/react-router";
import { AppShell } from "#/components/app-shell";
import { getSessionSnapshot, isAdmin } from "#/lib/auth";
import { useSession } from "#/lib/use-session";

export const Route = createFileRoute("/admin")({
	beforeLoad: ({ location }) => {
		if (!getSessionSnapshot()) {
			throw redirect({
				to: "/login",
				search: { redirect: location.pathname },
			});
		}
	},
	component: AdminLayout,
});

function AdminLayout() {
	const session = useSession();
	if (!session || !isAdmin(session)) {
		// Regular users are refused with a clear explanation and a way back.
		return (
			<AppShell>
				<div className="rise-in mx-auto max-w-md rounded-xl border border-line bg-card px-6 py-10 text-center shadow-[var(--shadow-card)]">
					<h1 className="text-lg font-semibold text-ink">Admins only</h1>
					<p className="mt-2 text-sm text-ink-mute">
						Managing events and seats is restricted to administrator accounts.
						Your account doesn't have admin access.
					</p>
					<div className="mt-6 flex justify-center">
						<Link
							to="/"
							className="inline-flex h-10 items-center justify-center rounded-[var(--radius-control)] border border-line-strong bg-card px-4 text-sm font-medium text-accent-800 transition-colors hover:bg-accent-50"
						>
							Back to events
						</Link>
					</div>
				</div>
			</AppShell>
		);
	}
	return (
		<AppShell>
			<Outlet />
		</AppShell>
	);
}
