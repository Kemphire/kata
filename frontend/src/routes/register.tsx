import {
	createFileRoute,
	Link,
	redirect,
	useNavigate,
} from "@tanstack/react-router";
import { type FormEvent, useState } from "react";
import { AuthGate } from "#/components/auth-gate";
import { Button, Field, Spinner, TextInput } from "#/components/ui";
import { register } from "#/lib/api";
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
	const navigate = useNavigate();
	const redirectTo = Route.useSearch().redirect;
	const [name, setName] = useState("");
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [error, setError] = useState<string | null>(null);
	const [submitting, setSubmitting] = useState(false);

	const submit = async (event: FormEvent) => {
		event.preventDefault();
		if (password.length < 8) {
			setError("Password needs at least 8 characters.");
			return;
		}
		setSubmitting(true);
		setError(null);
		try {
			await register(name, email, password);
			await navigate({ to: redirectTo ?? "/" });
		} catch (cause) {
			setError(
				cause instanceof Error
					? cause.message
					: "Registration failed. Please try again.",
			);
		} finally {
			setSubmitting(false);
		}
	};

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
						className="font-medium text-shell-100 underline decoration-shell-600 underline-offset-4 hover:text-white"
					>
						Sign in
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
				<Field label="Name" htmlFor="register-name">
					<TextInput
						id="register-name"
						autoComplete="name"
						required
						placeholder="Ada Lovelace"
						value={name}
						onChange={(e) => setName(e.target.value)}
					/>
				</Field>
				<Field label="Email" htmlFor="register-email">
					<TextInput
						id="register-email"
						type="email"
						autoComplete="email"
						required
						placeholder="you@example.com"
						value={email}
						onChange={(e) => setEmail(e.target.value)}
					/>
				</Field>
				<Field
					label="Password"
					htmlFor="register-password"
					hint="At least 8 characters."
				>
					<TextInput
						id="register-password"
						type="password"
						autoComplete="new-password"
						required
						placeholder="••••••••"
						value={password}
						onChange={(e) => setPassword(e.target.value)}
					/>
				</Field>
				<Button type="submit" size="lg" disabled={submitting}>
					{submitting ? <Spinner /> : null}
					{submitting ? "Creating account…" : "Create account"}
				</Button>
			</form>
		</AuthGate>
	);
}
