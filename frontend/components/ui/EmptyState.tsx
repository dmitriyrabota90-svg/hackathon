import Link from "next/link";

export function EmptyState({ title, description, actionHref, actionLabel }: { title: string; description: string; actionHref?: string; actionLabel?: string }) {
  return (
    <div className="app-card flex flex-col items-center justify-center px-6 py-12 text-center">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-profpat-border bg-profpat-secondary text-2xl text-profpat-blue">+</div>
      <h3 className="mt-4 text-lg font-semibold text-profpat-text">{title}</h3>
      <p className="mt-2 max-w-md text-sm leading-6 text-profpat-muted">{description}</p>
      {actionHref && actionLabel && (
        <Link href={actionHref} className="app-button mt-5">
          {actionLabel}
        </Link>
      )}
    </div>
  );
}
