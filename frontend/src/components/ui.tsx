import type { ButtonHTMLAttributes, ReactNode } from "react";

type Variant = "primary" | "secondary" | "ghost" | "danger" | "record";

const VARIANTS: Record<Variant, string> = {
  primary: "bg-brand-700 text-white hover:bg-brand-800 disabled:bg-slate-300 disabled:text-slate-600",
  secondary:
    "bg-white text-brand-800 ring-1 ring-inset ring-brand-700/30 hover:bg-brand-50",
  ghost: "text-slate-700 hover:bg-slate-100",
  danger: "bg-rose-700 text-white hover:bg-rose-800",
  record: "bg-record text-white hover:bg-rose-700",
};

export function Button({
  variant = "primary", size = "md", className = "", children, ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; size?: "md" | "lg"; children: ReactNode }) {
  const sizes = size === "lg" ? "min-h-14 px-6 text-base" : "min-h-12 px-5 text-[0.9375rem]";
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-full font-semibold transition-colors disabled:cursor-not-allowed ${sizes} ${VARIANTS[variant]} ${className}`}
      {...rest}
    >
      {children}
    </button>
  );
}

export function Card({ children, className = "", as: Tag = "section", ...rest }: {
  children: ReactNode; className?: string; as?: "section" | "div" | "article"; "aria-labelledby"?: string;
}) {
  return (
    <Tag className={`rounded-2xl bg-[#fffef9] p-5 ring-1 ring-[#d5d8ca] sm:p-6 ${className}`} {...rest}>
      {children}
    </Tag>
  );
}

export function Spinner({ label }: { label: string }) {
  return (
    <div role="status" aria-live="polite" className="flex items-center gap-3 text-slate-700">
      <span className="h-6 w-6 animate-spin rounded-full border-4 border-brand-200 border-t-brand-700" aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}

export function Alert({ kind = "info", title, children }: { kind?: "info" | "error" | "warning" | "success"; title?: string; children: ReactNode }) {
  const styles = {
    info: "bg-sky-50 text-sky-900 ring-sky-200",
    error: "bg-rose-50 text-rose-900 ring-rose-200",
    warning: "bg-amber-50 text-amber-900 ring-amber-200",
    success: "bg-emerald-50 text-emerald-900 ring-emerald-200",
  }[kind];
  return (
    <div role={kind === "error" ? "alert" : "status"} className={`rounded-xl p-4 ring-1 ${styles}`}>
      {title && <p className="font-semibold">{title}</p>}
      <div>{children}</div>
    </div>
  );
}

export function Badge({ children, tone = "slate" }: { children: ReactNode; tone?: "slate" | "good" | "fair" | "poor" | "brand" }) {
  const tones = {
    slate: "bg-slate-100 text-slate-700",
    good: "bg-emerald-100 text-emerald-800",
    fair: "bg-amber-100 text-amber-900",
    poor: "bg-rose-100 text-rose-800",
    brand: "bg-brand-100 text-brand-900",
  }[tone];
  return <span className={`inline-flex items-center rounded-full px-3 py-1 text-sm font-bold ${tones}`}>{children}</span>;
}
