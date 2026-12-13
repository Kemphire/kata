import { createFileRoute, Link, redirect } from "@tanstack/react-router";
import { AuthGate } from "#/components/auth-gate";
import { LoginForm } from "#/components/forms/login-form";
import { getSessionSnapshot } from "#/lib/auth";

export const Route = createFileRoute("/login")({
	validateSearch: (search: Record<string, unknown>) => {
		const redirect =
			typeof search.redirect === "string" && search.redirect.startsWith("/")
				? search.redirect
				: undefined;
		return redirect !== undefined ? { redirect } : {};
	},
	beforeLoad: ({ search }) => {
		if (getSessionSnapshot()) {
			throw redirect({ to: search.redirect ?? "/" });
		}
	},
	component: LoginPage,
});

function LoginPage() {
	const redirectTo = Route.useSearch().redirect;

	return (
		<AuthGate
			title="Welcome back"
			subtitle="Sign in to book and manage your tickets."
			footer={
				<>
					New here?{" "}
					<Link
						to="/register"
						search={{ redirect: redirectTo }}
						className="font-medium underline decoration-border underline-offset-4 transition-colors hover:text-main-foreground hover:decoration-main"
					>
						Create account
					</Link>
				</>
			}
		>
			<LoginForm redirectTo={redirectTo} />
		</AuthGate>
	);
}
