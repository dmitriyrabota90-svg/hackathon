"use client";

import Link from "next/link";
import { useState } from "react";
import { UploadDropzone } from "@/components/upload/UploadDropzone";
import { PageHeader } from "@/components/ui/PageHeader";
import { uploadFile } from "@/lib/api";
import { UploadResponse } from "@/lib/types";

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit() {
    if (!file) {
      setError("Выберите PDF или CSV.");
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await uploadFile(file));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Загрузка данных"
        description="Загрузите CSV или PDF. Система извлечёт поля, сохранит raw-данные и проверит готовность к ML-анализу."
      />

      <div className="grid gap-6 xl:grid-cols-[1fr_360px]">
        <div className="space-y-5">
          <UploadDropzone onFile={setFile} fileName={file?.name} />
          <div className="flex flex-wrap items-center gap-3">
            <button onClick={submit} disabled={loading || !file} className="app-button">
              {loading ? "Загрузка..." : "Загрузить и распознать"}
            </button>
            {file && <span className="text-sm text-profpat-muted">Тип файла будет определён автоматически по расширению.</span>}
          </div>

          {error && <div className="app-card border-profpat-red/30 bg-profpat-red/10 p-4 text-sm text-profpat-red">{error}</div>}

          {result && (
            <section className="app-card border-profpat-green/30 p-5">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h3 className="font-semibold text-profpat-text">Файл обработан</h3>
                  <p className="mt-1 text-sm text-profpat-muted">Статус: {result.parse_status}</p>
                </div>
                <Link href={`/uploads/${result.upload_id}`} className="app-button">
                  Перейти к результату
                </Link>
              </div>
              {result.warnings.length > 0 && (
                <ul className="mt-4 space-y-2 rounded-lg border border-profpat-orange/30 bg-profpat-orange/10 p-3 text-sm text-profpat-orange">
                  {result.warnings.map((warning) => <li key={warning}>{warning}</li>)}
                </ul>
              )}
            </section>
          )}
        </div>

        <aside className="space-y-4">
          <section className="app-card p-5">
            <h3 className="font-semibold text-profpat-text">Подсказка для теста</h3>
            <p className="mt-2 text-sm leading-6 text-profpat-muted">
              Используйте CSV с колонками: age, sex, profession, harmful_factors, work_experience_years, hearing_loss, diagnosis_codes.
            </p>
          </section>
          <section className="app-card p-5">
            <h3 className="font-semibold text-profpat-text">Что произойдёт после загрузки</h3>
            <div className="mt-4 space-y-3 text-sm text-profpat-muted">
              {["Сохранение файла", "Извлечение полей", "Проверка признаков", "Ручное дозаполнение при необходимости"].map((item, index) => (
                <div key={item} className="flex items-center gap-3">
                  <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-profpat-blue/10 text-xs font-bold text-profpat-blue">{index + 1}</span>
                  <span>{item}</span>
                </div>
              ))}
            </div>
          </section>
        </aside>
      </div>
    </div>
  );
}
