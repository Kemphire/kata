import { cva, type VariantProps } from "class-variance-authority";
import type { ButtonHTMLAttributes } from "react";
import { cn } from "#/lib/utils";

/**
 * Kata's button, from the neobrutalism vocabulary (ekmas/neobrutalism-components):
 * colored fill, 2px border, small hard shadow that presses in on hover.
 * Sleek tuning: 2px offsets, medium weight, `disabled` stays a real
 * disabled button — never removed or replaced with a placeholder.
 */
const buttonVariants = cva(
	"inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-base border-2 text-sm font-medium transition-all focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0",
	{
		variants: {
			variant: {
				primary:
					"border-border bg-main text-main-foreground shadow-shadow hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none active:bg-main-strong",
				secondary:
					"border-border bg-secondary-background text-foreground shadow-shadow hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none",
				ghost:
					"border-transparent bg-transparent text-foreground hover:bg-background",
				danger:
					"border-border bg-secondary-background text-danger-foreground shadow-shadow hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none",
				"danger-solid":
					"border-border bg-danger text-danger-ink shadow-shadow hover:translate-x-boxShadowX hover:translate-y-boxShadowY hover:shadow-none active:bg-danger-strong",
			},
			size: {
				sm: "h-9 px-3 text-[13px] [&_svg]:size-3.5",
				md: "h-10 px-4",
				lg: "h-11 px-5",
				icon: "size-10",
				"icon-sm": "size-9 [&_svg]:size-4",
			},
		},
		defaultVariants: {
			variant: "primary",
			size: "md",
		},
	},
);

function Button({
	variant,
	size,
	className,
	...props
}: ButtonHTMLAttributes<HTMLButtonElement> &
	VariantProps<typeof buttonVariants>) {
	return (
		<button
			data-slot="button"
			className={cn(buttonVariants({ variant, size, className }))}
			{...props}
		/>
	);
}

export { Button, buttonVariants };
