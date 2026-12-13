import { useForm } from "@tanstack/react-form";
import { useNavigate } from "@tanstack/react-router";
import { StringField } from "#/components/forms/form-fields";
import { Button } from "#/components/ui/button";
import { Spinner } from "#/components/ui/feedback";
import { useRegister } from "#/lib/queries";
import { type RegisterInput, registerFormSchema } from "#/lib/schemas";

/**
 * Registration: the email field validates with a debounced async validator
 * so a half-typed address isn't flagged on every keystroke. Server errors
 * come from the register mutation, not local state.
 */
export function RegisterForm({ redirectTo }: { redirectTo?: string }) {
	const navigate = useNavigate();
	const registerMutation = useRegister();

	const form = useForm({
		defaultValues: { name: "", email: "", password: "" } as RegisterInput,
		onSubmit: async ({ value }) => {
			try {
				await registerMutation.mutateAsync(value);
				await navigate({ to: redirectTo ?? "/" });
			} catch {
				// The failure renders from registerMutation.error below.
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
			{registerMutation.error ? (
				<p
					className="rounded-base border-2 border-danger bg-danger-soft px-3 py-2 text-sm text-danger-foreground"
					role="alert"
				>
					{registerMutation.error.message}
				</p>
			) : null}
			<form.Field
				name="name"
				validators={{ onChange: registerFormSchema.entries.name }}
			>
				{(field) => (
					<StringField
						label="Name"
						htmlFor="register-name"
						field={field}
						inputProps={{ autoComplete: "name", placeholder: "Kartikey Shahi" }}
					/>
				)}
			</form.Field>
			<form.Field
				name="email"
				asyncDebounceMs={300}
				validators={{
					onChangeAsync: async ({ value }) => {
						const result =
							await registerFormSchema.entries.email["~standard"].validate(
								value,
							);
						return result.issues?.map((issue) => issue.message);
					},
				}}
			>
				{(field) => (
					<StringField
						label="Email"
						htmlFor="register-email"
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
				validators={{ onChange: registerFormSchema.entries.password }}
			>
				{(field) => (
					<StringField
						label="Password"
						htmlFor="register-password"
						hint="At least 8 characters."
						field={field}
						inputProps={{
							type: "password",
							autoComplete: "new-password",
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
						disabled={!canSubmit || isSubmitting || registerMutation.isPending}
					>
						{isSubmitting || registerMutation.isPending ? <Spinner /> : null}
						{isSubmitting || registerMutation.isPending
							? "Creating account…"
							: "Create account"}
					</Button>
				)}
			</form.Subscribe>
		</form>
	);
}
