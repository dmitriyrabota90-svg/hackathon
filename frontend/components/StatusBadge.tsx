import type { ReactNode } from "react";

export type BadgeTone = "green" | "yellow" | "red" | "blue" | "purple" | "slate";

const tones: Record<BadgeTone, string> = {
  green: "border-profpat-green/30 bg-profpat-green/10 text-profpat-green",
  yellow: "border-profpat-orange/30 bg-profpat-orange/10 text-profpat-orange",
  red: "border-profpat-red/30 bg-profpat-red/10 text-profpat-red",
  blue: "border-profpat-blue/30 bg-profpat-blue/10 text-profpat-blue",
  purple: "border-profpat-purple/30 bg-profpat-purple/10 text-profpat-purple",
  slate: "border-profpat-border bg-profpat-secondary text-profpat-muted",
};

export function StatusBadge({ children, tone = "slate" }: { children: ReactNode; tone?: BadgeTone }) {
  return <span className={`inline-flex items-center rounded-md border px-2.5 py-1 text-xs font-semibold ${tones[tone]}`}>{children}</span>;
}
