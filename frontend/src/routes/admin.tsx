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
				<div className="rise-in mx-auto max-w-md rounded-base border-2 border-border bg-secondary-background px-6 py-10 text-center shadow-shadow">
					<h1 className="text-xl">Admins only</h1>
					<p className="mt-2 text-sm text-muted-foreground">
						Managing events and seats is restricted to administrator accounts.
						Your account doesn't have admin access.
					</p>
					<div className="mt-6 flex justify-center">
						<Link
							to="/"
							className="inline-flex h-10 items-center justify-center rounded-base border-2 border-border bg-secondary-background px-4 text-sm font-medium shadow-shadow transition-all hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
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
