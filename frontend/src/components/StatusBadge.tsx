interface StatusBadgeProps {
  variant: "verified" | "pending" | "needs_revision" | "mastered" | "met_self" | "blocked" | "gap";
  label?: string;
}

const STYLES: Record<StatusBadgeProps["variant"], { bg: string; text: string; defaultLabel: string }> = {
  verified: { bg: "bg-teal-50 border-teal-200", text: "text-teal-800", defaultLabel: "Verified" },
  mastered: { bg: "bg-teal-50 border-teal-200", text: "text-teal-800", defaultLabel: "Verified Mastered" },
  met_self: { bg: "bg-indigo-50 border-indigo-200", text: "text-indigo-800", defaultLabel: "Self-Reported Met" },
  pending: { bg: "bg-amber-50 border-amber-200", text: "text-amber-800", defaultLabel: "Pending Review" },
  needs_revision: { bg: "bg-rose-50 border-rose-200", text: "text-rose-800", defaultLabel: "Needs Revision" },
  blocked: { bg: "bg-rose-50 border-rose-200", text: "text-rose-800", defaultLabel: "Prereq Blocked" },
  gap: { bg: "bg-slate-100 border-slate-300", text: "text-slate-700", defaultLabel: "Skill Gap" },
};

export function StatusBadge({ variant, label }: StatusBadgeProps) {
  const cfg = STYLES[variant];
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cfg.bg} ${cfg.text}`}
    >
      {label ?? cfg.defaultLabel}
    </span>
  );
}
