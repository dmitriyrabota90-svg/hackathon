"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { DoctorDecisionForm } from "@/components/predictions/DoctorDecisionForm";
import { StatusBadge } from "@/components/StatusBadge";
import { PageHeader } from "@/components/ui/PageHeader";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { getPrediction, saveDoctorDecision } from "@/lib/api";
import { DoctorDecisionPayload, Prediction } from "@/lib/types";

function confidenceTone(value: string) {
  if (value === "high") return "green" as const;
  if (value === "medium") return "yellow" as const;
  if (value === "low") return "red" as const;
  return "slate" as const;
}

export default function PredictionPage() {
  const params = useParams<{ id: string }>();
  const predictionId = Number(params.id);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    getPrediction(predictionId)
      .then(setPrediction)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Не удалось загрузить prediction."));
  }, [predictionId]);

  if (error) return <div className="app-card border-profpat-red/30 bg-profpat-red/10 p-4 text-sm text-profpat-red">{error}</div>;
  if (!prediction) return <div className="app-card p-4 text-sm text-profpat-muted">Загрузка...</div>;

  const examId = prediction.examination?.id;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Результат ML-модели"
        description={`Версия модели: ${prediction.model_version}. Результат является рекомендацией и требует проверки профпатолога.`}
      />

      <section className="app-card border-profpat-orange/30 bg-profpat-orange/10 p-5 text-profpat-orange">
        Решение ML-модели не является финальным. Финальное заключение принимает профпатолог.
      </section>

      <div className="grid gap-5 lg:grid-cols-[1fr_1fr_320px]">
        <section className="app-card p-5">
          <h3 className="font-semibold text-profpat-text">Пациент</h3>
          <dl className="mt-4 space-y-3 text-sm">
            <div><dt className="text-profpat-muted">ФИО</dt><dd className="font-medium text-profpat-text">{prediction.patient?.full_name ?? "—"}</dd></div>
            <div><dt className="text-profpat-muted">Возраст</dt><dd>{prediction.patient?.age ?? "—"}</dd></div>
            <div><dt className="text-profpat-muted">Пол</dt><dd>{prediction.patient?.sex ?? "—"}</dd></div>
          </dl>
        </section>
        <section className="app-card p-5">
          <h3 className="font-semibold text-profpat-text">Обследование</h3>
          <dl className="mt-4 space-y-3 text-sm">
            <div><dt className="text-profpat-muted">Профессия</dt><dd className="font-medium text-profpat-text">{prediction.examination?.profession ?? "—"}</dd></div>
            <div><dt className="text-profpat-muted">Стаж</dt><dd>{prediction.examination?.work_experience_years ?? "—"}</dd></div>
            <div><dt className="text-profpat-muted">Факторы</dt><dd>{prediction.examination?.harmful_factors ?? "—"}</dd></div>
          </dl>
        </section>
        <section className="app-card p-5">
          <h3 className="font-semibold text-profpat-text">Статус</h3>
          <div className="mt-4">
            <StatusBadge tone="yellow">Требует проверки профпатолога</StatusBadge>
          </div>
          <p className="mt-4 text-sm leading-6 text-profpat-muted">Модель помогает найти возможные статьи, но не заменяет медицинское заключение.</p>
        </section>
      </div>

      <section className="app-card p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h3 className="text-lg font-semibold text-profpat-text">Предложение ML-модели</h3>
          <StatusBadge tone="yellow">{prediction.status}</StatusBadge>
        </div>
        <div className="mt-5 grid gap-4 lg:grid-cols-2">
          {prediction.predicted_articles.map((article) => (
            <article key={article.article_code} className="rounded-xl border border-profpat-border bg-profpat-secondary p-5">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="text-2xl font-black text-profpat-blue">{article.article_code}</div>
                  <h4 className="mt-1 font-semibold text-profpat-text">{article.article_title}</h4>
                </div>
                <StatusBadge tone={confidenceTone(article.confidence)}>{article.confidence}</StatusBadge>
              </div>
              <div className="mt-4">
                <div className="mb-2 flex items-center justify-between text-sm">
                  <span className="text-profpat-muted">Вероятность</span>
                  <span className="font-semibold text-profpat-text">{Math.round(article.probability * 100)}%</span>
                </div>
                <ProgressBar value={article.probability} />
              </div>
              <ul className="mt-4 space-y-2 text-sm text-profpat-muted">
                {article.evidence.map((item) => <li key={item} className="flex gap-2"><span className="text-profpat-green">✓</span><span>{item}</span></li>)}
              </ul>
            </article>
          ))}
          {prediction.predicted_articles.length === 0 && <div className="rounded-lg border border-dashed border-profpat-border p-5 text-sm text-profpat-muted">Модель не предложила статей.</div>}
        </div>
        {prediction.warnings.length > 0 && (
          <div className="mt-4 rounded-lg border border-profpat-orange/30 bg-profpat-orange/10 p-3 text-sm text-profpat-orange">
            {prediction.warnings.join(" ")}
          </div>
        )}
      </section>

      {saved && <div className="app-card border-profpat-green/30 bg-profpat-green/10 p-4 text-sm text-profpat-green">Решение профпатолога сохранено</div>}

      {examId && (
        <section className="app-card p-5">
          <h3 className="mb-4 text-lg font-semibold text-profpat-text">Решение профпатолога</h3>
          <DoctorDecisionForm
            predictionId={prediction.prediction_id}
            examinationId={examId}
            articles={prediction.predicted_articles}
            onSubmit={async (payload: DoctorDecisionPayload) => {
              await saveDoctorDecision(payload);
              setSaved(true);
            }}
          />
        </section>
      )}
    </div>
  );
}
