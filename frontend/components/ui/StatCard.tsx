import type { ReactNode } from "react";

const accents = {
  blue: { line: "from-profpat-blue to-blue-700", icon: "text-profpat-blue" },
  green: { line: "from-profpat-green to-emerald-700", icon: "text-profpat-green" },
  orange: { line: "from-profpat-orange to-amber-700", icon: "text-profpat-orange" },
  red: { line: "from-profpat-red to-red-700", icon: "text-profpat-red" },
  purple: { line: "from-profpat-purple to-violet-700", icon: "text-profpat-purple" },
};

export type StatAccent = keyof typeof accents;

export function StatCard({
  label,
  value,
  description,
  icon,
  accent = "blue",
}: {
  label: string;
  value: ReactNode;
  description: string;
  icon: ReactNode;
  accent?: StatAccent;
}) {
  return (
    <section className="app-card relative overflow-hidden p-5">
      <div className={`absolute inset-x-0 top-0 h-1 bg-gradient-to-r ${accents[accent].line}`} />
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs font-semibold uppercase tracking-[0.12em] text-profpat-muted">{label}</div>
          <div className="mt-3 text-3xl font-black tracking-tight text-profpat-text">{value}</div>
          <p className="mt-2 text-xs leading-5 text-profpat-muted">{description}</p>
        </div>
        <div className={`flex h-11 w-11 items-center justify-center rounded-xl bg-profpat-secondary text-lg ${accents[accent].icon}`}>
          {icon}
        </div>
      </div>
    </section>
  );
}
