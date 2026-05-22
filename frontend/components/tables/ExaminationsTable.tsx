import Link from "next/link";
import { StatusBadge, BadgeTone } from "@/components/StatusBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import { ExaminationListItem } from "@/lib/types";

function tone(value: string): BadgeTone {
  if (["complete", "ready_for_ml", "fit", "decision_saved"].includes(value)) return "green";
  if (["not_saved", "not_started", "requires_doctor_review", "unclear", "parsed_with_warnings"].includes(value)) return "yellow";
  if (["requires_manual_input", "not_fit", "failed"].includes(value)) return "red";
  if (["prediction_created"].includes(value)) return "blue";
  return "slate";
}

export function ExaminationsTable({ rows }: { rows: ExaminationListItem[] }) {
  if (rows.length === 0) {
    return (
      <EmptyState
        title="Обследования пока не загружены"
        description="Загрузите CSV или PDF, чтобы система извлекла признаки и подготовила данные к ML-анализу."
        actionHref="/upload"
        actionLabel="Загрузить данные"
      />
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-profpat-border bg-profpat-card">
      <div className="overflow-x-auto">
        <table className="app-table min-w-[1040px]">
          <thead>
            <tr>
              <th>ФИО</th>
              <th>Возраст</th>
              <th>Профессия</th>
              <th>Факторы</th>
              <th>Данные</th>
              <th>ML</th>
              <th>Решение</th>
              <th>Дата</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td>
                  <Link href="/examinations" className="font-semibold text-profpat-blue hover:text-blue-300">
                    {row.patient_full_name ?? `Обследование #${row.id}`}
                  </Link>
                </td>
                <td>{row.patient_age ?? "—"}</td>
                <td className="max-w-[220px] truncate">{row.profession ?? "—"}</td>
                <td className="max-w-[260px] truncate text-profpat-muted">{row.harmful_factors ?? "—"}</td>
                <td><StatusBadge tone={tone(row.data_status)}>{row.data_status}</StatusBadge></td>
                <td><StatusBadge tone={tone(row.ml_status)}>{row.ml_status}</StatusBadge></td>
                <td><StatusBadge tone={tone(row.decision_status)}>{row.decision_status}</StatusBadge></td>
                <td className="whitespace-nowrap text-profpat-muted">{new Date(row.created_at).toLocaleString("ru-RU")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
