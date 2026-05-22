import { AuditLogItem } from "@/lib/types";
import { StatusBadge } from "@/components/StatusBadge";

export function Timeline({ rows }: { rows: AuditLogItem[] }) {
  if (rows.length === 0) {
    return <div className="rounded-lg border border-dashed border-profpat-border p-4 text-sm text-profpat-muted">История пока пуста.</div>;
  }

  return (
    <div className="space-y-3">
      {rows.slice(0, 8).map((row) => (
        <div key={row.id} className="relative border-l border-profpat-border pl-4">
          <div className="absolute -left-[5px] top-1.5 h-2.5 w-2.5 rounded-full bg-profpat-blue" />
          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge tone="blue">{row.action}</StatusBadge>
            <span className="text-xs text-profpat-muted">{new Date(row.created_at).toLocaleString("ru-RU")}</span>
            <span className="text-xs text-profpat-muted">{row.user_display_name ?? "Профпатолог"}</span>
          </div>
          {row.comment && <p className="mt-1 text-sm text-profpat-text">{row.comment}</p>}
        </div>
      ))}
    </div>
  );
}
