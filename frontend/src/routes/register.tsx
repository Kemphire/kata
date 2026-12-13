import { createFileRoute, Link, redirect } from "@tanstack/react-router";
import { AuthGate } from "#/components/auth-gate";
import { RegisterForm } from "#/components/forms/register-form";
import { getSessionSnapshot } from "#/lib/auth";

export const Route = createFileRoute("/register")({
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
	component: RegisterPage,
});

function RegisterPage() {
	const redirectTo = Route.useSearch().redirect;

	return (
		<AuthGate
			title="Create your account"
			subtitle="One account for every event you book."
			footer={
				<>
					Already have an account?{" "}
					<Link
						to="/login"
						search={{ redirect: redirectTo }}
						className="font-medium underline decoration-border underline-offset-4 transition-colors hover:text-main-foreground hover:decoration-main"
					>
						Sign in
					</Link>
				</>
			}
		>
			<RegisterForm redirectTo={redirectTo} />
		</AuthGate>
	);
}
