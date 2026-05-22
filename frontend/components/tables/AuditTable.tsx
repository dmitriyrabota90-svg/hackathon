import { StatusBadge, BadgeTone } from "@/components/StatusBadge";
import { AuditLogItem } from "@/lib/types";

function actionTone(action: string): BadgeTone {
  if (["parse_failed", "ml_prediction_failed"].includes(action)) return "red";
  if (["requires_ocr", "feature_validation_failed", "manual_field_update"].includes(action)) return "yellow";
  if (["ml_prediction_completed", "feature_validation_passed"].includes(action)) return "blue";
  if (["doctor_decision_created", "doctor_article_added"].includes(action)) return "green";
  return "slate";
}

export function AuditTable({ rows }: { rows: AuditLogItem[] }) {
  return (
    <div className="overflow-hidden rounded-xl border border-profpat-border bg-profpat-card">
      <div className="overflow-x-auto">
        <table className="app-table min-w-[920px]">
          <thead>
            <tr>
              <th>Дата</th>
              <th>Пользователь</th>
              <th>Entity</th>
              <th>Action</th>
              <th>Комментарий</th>
              <th>Old / New</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id} className="align-top">
                <td className="whitespace-nowrap text-profpat-muted">{new Date(row.created_at).toLocaleString("ru-RU")}</td>
                <td>{row.user_display_name ?? "Профпатолог"}</td>
                <td>
                  <StatusBadge tone="purple">{row.entity_type} #{row.entity_id}</StatusBadge>
                </td>
                <td><StatusBadge tone={actionTone(row.action)}>{row.action}</StatusBadge></td>
                <td className="max-w-xs text-profpat-muted">{row.comment ?? "—"}</td>
                <td>
                  <details>
                    <summary className="cursor-pointer text-sm font-semibold text-profpat-blue">Показать</summary>
                    <pre className="mt-2 max-w-md overflow-auto rounded-lg border border-profpat-border bg-profpat-primary p-3 text-xs text-profpat-text">
                      {JSON.stringify({ old: row.old_value, new: row.new_value }, null, 2)}
                    </pre>
                  </details>
                </td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={6} className="text-center text-profpat-muted">Событий пока нет.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
