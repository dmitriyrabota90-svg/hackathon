"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { ManualFieldsForm } from "@/components/forms/ManualFieldsForm";
import { StatusBadge } from "@/components/StatusBadge";
import { Timeline } from "@/components/ui/Timeline";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { ApiError, getExaminationHistory, getExtractedData, getUpload, runPrediction, saveManualFields } from "@/lib/api";
import { AuditLogItem, ExtractedData, UploadedFile } from "@/lib/types";

function valueToString(value: unknown) {
  if (Array.isArray(value)) return value.join(", ");
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

export default function UploadResultPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const uploadId = Number(params.id);
  const [upload, setUpload] = useState<UploadedFile | null>(null);
  const [items, setItems] = useState<ExtractedData[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [history, setHistory] = useState<AuditLogItem[]>([]);

  async function refresh() {
    setLoading(true);
    try {
      const [nextUpload, nextItems] = await Promise.all([getUpload(uploadId), getExtractedData(uploadId)]);
      setUpload(nextUpload);
      setItems(nextItems);
      const examinationId = nextItems[0]?.examination_id;
      if (examinationId) setHistory(await getExaminationHistory(examinationId));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить данные.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refresh();
  }, [uploadId]);

  const item = items[0];
  const canRunMl = Boolean(item?.is_complete && item.examination_id);
  const raw = useMemo(() => JSON.stringify(upload?.raw_data ?? {}, null, 2), [upload]);
  const extractedEntries = Object.entries(item?.extracted_fields ?? {});

  async function startPrediction() {
    if (!item?.examination_id) return;
    setError(null);
    try {
      const prediction = await runPrediction(item.examination_id);
      router.push(`/predictions/${prediction.prediction_id}`);
    } catch (err) {
      if (err instanceof ApiError && typeof err.detail !== "string") {
        setError(err.detail.message ?? "Недостаточно данных для ML-модели.");
      } else {
        setError(err instanceof Error ? err.message : "Ошибка запуска ML.");
      }
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Результат распознавания"
        description={upload ? `${upload.original_filename} · ${upload.file_type.toUpperCase()}` : "Проверяем извлечённые поля и готовность к ML-анализу."}
        actions={<Link href="/examinations" className="app-button-secondary">К обследованиям</Link>}
      />

      {loading && <div className="app-card p-4 text-sm text-profpat-muted">Загрузка...</div>}
      {error && <div className="app-card border-profpat-red/30 bg-profpat-red/10 p-4 text-sm text-profpat-red">{error}</div>}
      {message && <div className="app-card border-profpat-green/30 bg-profpat-green/10 p-4 text-sm text-profpat-green">{message}</div>}

      {upload && item && (
        <>
          <div className="grid gap-4 md:grid-cols-4">
            <StatCard label="Статус обработки" value={upload.parse_status} description="Parser service" icon="≡" accent={upload.parse_status === "parsed" ? "green" : "orange"} />
            <StatCard label="Полнота данных" value={item.is_complete ? "Готово" : "Нужно заполнить"} description="Feature contract" icon="✓" accent={item.is_complete ? "green" : "red"} />
            <StatCard label="Missing fields" value={item.missing_required_fields.length} description="Обязательные признаки" icon="!" accent={item.missing_required_fields.length > 0 ? "red" : "green"} />
            <StatCard label="Low confidence" value={item.low_confidence_fields.length} description="Поля на проверку" icon="•" accent={item.low_confidence_fields.length > 0 ? "orange" : "blue"} />
          </div>

          {(upload.warnings.length > 0 || item.warnings.length > 0) && (
            <section className="app-card border-profpat-orange/30 bg-profpat-orange/10 p-4 text-sm text-profpat-orange">
              {[...upload.warnings, ...item.warnings].map((warning) => <div key={warning}>{warning}</div>)}
            </section>
          )}

          <section className="app-card p-5">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <h3 className="font-semibold text-profpat-text">Извлечённые поля</h3>
              <StatusBadge tone={item.is_complete ? "green" : "red"}>{item.is_complete ? "Данные полные" : "Нужен ввод"}</StatusBadge>
            </div>
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {extractedEntries.map(([key, value]) => (
                <div key={key} className="rounded-lg border border-profpat-border bg-profpat-secondary p-3">
                  <div className="text-xs font-semibold uppercase tracking-[0.12em] text-profpat-muted">{key}</div>
                  <div className="mt-1 break-words text-sm text-profpat-text">{valueToString(value)}</div>
                </div>
              ))}
              {extractedEntries.length === 0 && <div className="text-sm text-profpat-muted">Поля не распознаны.</div>}
            </div>
            {item.missing_required_fields.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {item.missing_required_fields.map((field) => <StatusBadge key={field} tone="red">{field}</StatusBadge>)}
              </div>
            )}
            {item.low_confidence_fields.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-2">
                {item.low_confidence_fields.map((field) => <StatusBadge key={field} tone="yellow">{field}</StatusBadge>)}
              </div>
            )}
          </section>

          <section className="app-card p-5">
            <h3 className="mb-4 font-semibold text-profpat-text">Ручное дозаполнение данных</h3>
            <ManualFieldsForm
              onSubmit={async (fields) => {
                await saveManualFields(uploadId, fields);
                setMessage("Поля сохранены, полнота данных пересчитана.");
                await refresh();
              }}
            />
          </section>

          <section className="app-card p-5">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h3 className="font-semibold text-profpat-text">ML-анализ</h3>
                <p className="mt-1 text-sm text-profpat-muted">
                  {canRunMl ? "Данных достаточно для запуска модели." : "Недостаточно данных для запуска ML-модели. Заполните обязательные поля."}
                </p>
              </div>
              <button onClick={startPrediction} disabled={!canRunMl} className="app-button">
                Запустить ML-анализ
              </button>
            </div>
          </section>

          <details className="app-card p-5">
            <summary className="cursor-pointer font-semibold text-profpat-text">Raw text / raw data</summary>
            <pre className="mt-4 max-h-[360px] overflow-auto rounded-lg border border-profpat-border bg-profpat-primary p-4 text-xs text-profpat-text">{upload.raw_text || raw}</pre>
          </details>

          <section className="app-card p-5">
            <h3 className="mb-4 font-semibold text-profpat-text">История по обследованию</h3>
            <Timeline rows={history} />
          </section>
        </>
      )}
    </div>
  );
}
