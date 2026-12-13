import type { SVGProps } from "react";

/**
 * Small authored icon set — one 1.75px stroke, round caps, 24px grid.
 * Decorative by default; aria-hidden is set once on the shared wrapper.
 */
function Svg(props: SVGProps<SVGSVGElement>) {
	return (
		<svg
			width={16}
			height={16}
			viewBox="0 0 24 24"
			fill="none"
			stroke="currentColor"
			strokeWidth={1.75}
			strokeLinecap="round"
			strokeLinejoin="round"
			aria-hidden="true"
			focusable="false"
			{...props}
		/>
	);
}

export function SearchIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<circle cx="11" cy="11" r="7" />
			<path d="m20 20-3.2-3.2" />
		</Svg>
	);
}

export function PlusIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M12 5v14M5 12h14" />
		</Svg>
	);
}

export function MinusIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M5 12h14" />
		</Svg>
	);
}

export function CloseIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M6 6l12 12M18 6L6 18" />
		</Svg>
	);
}

export function TrashIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M4 7h16M10 11v6M14 11v6M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2" />
		</Svg>
	);
}

export function PencilIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-3-3L5 17v3zM14.5 6.5l3 3" />
		</Svg>
	);
}

export function CheckIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="m5 13 4.5 4.5L19 7" />
		</Svg>
	);
}

export function ChevronDownIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="m7 10 5 5 5-5" />
		</Svg>
	);
}

export function ArrowRightIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M5 12h14m-6-6 6 6-6 6" />
		</Svg>
	);
}

export function SignOutIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M15 4h4a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-4M10 8l-4 4 4 4M6 12h10" />
		</Svg>
	);
}

export function AlertIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<circle cx="12" cy="12" r="9" />
			<path d="M12 8v4.5M12 16h.01" />
		</Svg>
	);
}

export function ClockIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<circle cx="12" cy="12" r="9" />
			<path d="M12 7v5l3 2" />
		</Svg>
	);
}

export function TicketIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6Z" />
			<path d="M13.5 5v2M13.5 11v2M13.5 17v2" strokeDasharray="0.1 3.4" />
		</Svg>
	);
}

export function CalendarIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<rect x="4" y="5" width="16" height="16" rx="2" />
			<path d="M8 3v4M16 3v4M4 10h16" />
		</Svg>
	);
}

export function SquarePlusIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<rect x="3.5" y="3.5" width="17" height="17" rx="3" />
			<path d="M12 8v8M8 12h8" />
		</Svg>
	);
}

export function SunIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<circle cx="12" cy="12" r="4" />
			<path d="M12 2v2.5M12 19.5V22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M2 12h2.5M19.5 12H22M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8" />
		</Svg>
	);
}

export function MoonIcon(props: SVGProps<SVGSVGElement>) {
	return (
		<Svg {...props}>
			<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z" />
		</Svg>
	);
}
