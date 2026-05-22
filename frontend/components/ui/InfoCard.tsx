import type { ReactNode } from "react";

export function InfoCard({ title, children, icon }: { title: string; children: ReactNode; icon?: ReactNode }) {
  return (
    <section className="app-card p-5 transition hover:border-profpat-blue/40 hover:bg-profpat-hover">
      <div className="flex items-start gap-4">
        {icon && <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-profpat-blue/10 text-profpat-blue">{icon}</div>}
        <div>
          <h3 className="font-semibold text-profpat-text">{title}</h3>
          <div className="mt-2 text-sm leading-6 text-profpat-muted">{children}</div>
        </div>
      </div>
    </section>
  );
}
