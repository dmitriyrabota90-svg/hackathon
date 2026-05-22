import type { ReactNode } from "react";

export function PageHeader({ title, description, actions }: { title: string; description?: string; actions?: ReactNode }) {
  return (
    <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div>
        <div className="text-xs font-semibold uppercase tracking-[0.16em] text-profpat-blue">ПрофПат AI</div>
        <h2 className="mt-2 text-2xl font-bold tracking-tight text-profpat-text">{title}</h2>
        {description && <p className="mt-2 max-w-3xl text-sm leading-6 text-profpat-muted">{description}</p>}
      </div>
      {actions && <div className="flex shrink-0 items-center gap-2">{actions}</div>}
    </div>
  );
}
