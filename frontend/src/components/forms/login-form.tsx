import { useForm } from "@tanstack/react-form";
import { useNavigate } from "@tanstack/react-router";
import { StringField } from "#/components/forms/form-fields";
import { Button } from "#/components/ui/button";
import { Spinner } from "#/components/ui/feedback";
import { useLogin } from "#/lib/queries";
import { type LoginInput, loginFormSchema } from "#/lib/schemas";

/**
 * Sign-in: TanStack Form owns the fields, valibot validates them, and the
 * server's verdict comes from the login mutation — no local error state.
 */
export function LoginForm({ redirectTo }: { redirectTo?: string }) {
	const navigate = useNavigate();
	const loginMutation = useLogin();

	const form = useForm({
		defaultValues: { email: "", password: "" } as LoginInput,
		onSubmit: async ({ value }) => {
			try {
				await loginMutation.mutateAsync(value);
				await navigate({ to: redirectTo ?? "/" });
			} catch {
				// The failure renders from loginMutation.error below.
			}
		},
	});

	return (
		<form
			onSubmit={(event) => {
				event.preventDefault();
				form.handleSubmit();
			}}
			className="flex flex-col gap-4"
			noValidate
		>
			{loginMutation.error ? (
				<p
					className="rounded-base border-2 border-danger bg-danger-soft px-3 py-2 text-sm text-danger-foreground"
					role="alert"
				>
					{loginMutation.error.message}
				</p>
			) : null}
			<form.Field
				name="email"
				validators={{ onChange: loginFormSchema.entries.email }}
			>
				{(field) => (
					<StringField
						label="Email"
						htmlFor="login-email"
						field={field}
						inputProps={{
							type: "email",
							autoComplete: "email",
							placeholder: "you@example.com",
						}}
					/>
				)}
			</form.Field>
			<form.Field
				name="password"
				validators={{ onChange: loginFormSchema.entries.password }}
			>
				{(field) => (
					<StringField
						label="Password"
						htmlFor="login-password"
						field={field}
						inputProps={{
							type: "password",
							autoComplete: "current-password",
							placeholder: "••••••••",
						}}
					/>
				)}
			</form.Field>
			<form.Subscribe
				selector={(state) => [state.canSubmit, state.isSubmitting] as const}
			>
				{([canSubmit, isSubmitting]) => (
					<Button
						type="submit"
						size="lg"
						disabled={!canSubmit || isSubmitting || loginMutation.isPending}
					>
						{isSubmitting || loginMutation.isPending ? <Spinner /> : null}
						{isSubmitting || loginMutation.isPending
							? "Signing in…"
							: "Sign in"}
					</Button>
				)}
			</form.Subscribe>
		</form>
	);
}
