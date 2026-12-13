import {
	createFileRoute,
	Link,
	redirect,
	useNavigate,
} from "@tanstack/react-router";
import { type FormEvent, useState } from "react";
import { AuthGate } from "#/components/auth-gate";
import { Button, Field, Spinner, TextInput } from "#/components/ui";
import { login } from "#/lib/api";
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
	const navigate = useNavigate();
	const redirectTo = Route.useSearch().redirect;
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [error, setError] = useState<string | null>(null);
	const [submitting, setSubmitting] = useState(false);

	const submit = async (event: FormEvent) => {
		event.preventDefault();
		setSubmitting(true);
		setError(null);
		try {
			await login(email, password);
			await navigate({ to: redirectTo ?? "/" });
		} catch (cause) {
			setError(
				cause instanceof Error
					? cause.message
					: "Sign-in failed. Please try again.",
			);
		} finally {
			setSubmitting(false);
		}
	};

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
						className="font-medium text-shell-100 underline decoration-shell-600 underline-offset-4 hover:text-white"
					>
						Create an account
					</Link>
				</>
			}
		>
			{error ? (
				<p
					className="rounded-[var(--radius-control)] bg-danger-100 px-3 py-2 text-sm text-danger-700"
					role="alert"
				>
					{error}
				</p>
			) : null}
			<form onSubmit={submit} className="flex flex-col gap-4" noValidate>
				<Field label="Email" htmlFor="login-email">
					<TextInput
						id="login-email"
						type="email"
						autoComplete="email"
						required
						placeholder="you@example.com"
						value={email}
						onChange={(e) => setEmail(e.target.value)}
					/>
				</Field>
				<Field label="Password" htmlFor="login-password">
					<TextInput
						id="login-password"
						type="password"
						autoComplete="current-password"
						required
						placeholder="••••••••"
						value={password}
						onChange={(e) => setPassword(e.target.value)}
					/>
				</Field>
				<Button type="submit" size="lg" disabled={submitting}>
					{submitting ? <Spinner /> : null}
					{submitting ? "Signing in…" : "Sign in"}
				</Button>
			</form>
		</AuthGate>
	);
}
