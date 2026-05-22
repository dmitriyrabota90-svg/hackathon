"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { DoctorDecisionPayload, PredictedArticle } from "@/lib/types";
import { doctorDecisionSchema, DoctorDecisionFormValues } from "@/lib/validation";

export function DoctorDecisionForm({
  predictionId,
  examinationId,
  articles,
  onSubmit,
}: {
  predictionId: number;
  examinationId: number;
  articles: PredictedArticle[];
  onSubmit: (payload: DoctorDecisionPayload) => Promise<void>;
}) {
  const [selected, setSelected] = useState(() => new Set(articles.map((article) => article.article_code)));
  const { register, handleSubmit, formState } = useForm<DoctorDecisionFormValues>({
    resolver: zodResolver(doctorDecisionSchema),
    defaultValues: { final_status: "unclear" },
  });

  return (
    <form
      className="space-y-5"
      onSubmit={handleSubmit(async (values) => {
        const manual =
          values.manual_article_code && values.manual_article_title
            ? [{ article_code: values.manual_article_code, article_title: values.manual_article_title }]
            : [];
        await onSubmit({
          prediction_id: predictionId,
          examination_id: examinationId,
          final_status: values.final_status,
          correction_reason: values.correction_reason,
          doctor_comment: values.doctor_comment,
          selected_articles: articles
            .filter((article) => selected.has(article.article_code))
            .map((article) => ({ article_code: article.article_code, article_title: article.article_title })),
          added_manual_articles: manual,
          user_display_name: "Профпатолог MVP",
        });
      })}
    >
      <div className="grid gap-4 md:grid-cols-2">
        <label className="block">
          <span className="app-label">Итоговый статус</span>
          <select {...register("final_status")} className="app-input mt-1">
            <option value="fit">Годен</option>
            <option value="not_fit">Не годен</option>
            <option value="needs_additional_exam">Нужно дообследование</option>
            <option value="unclear">Неясно</option>
          </select>
        </label>
        <label className="block">
          <span className="app-label">Причина исправления</span>
          <select {...register("correction_reason")} className="app-input mt-1">
            <option value="">Без исправления</option>
            <option value="model_wrong_article">Модель указала неверную статью</option>
            <option value="missing_data">Недостаточно данных</option>
            <option value="bad_pdf_recognition">Ошибка распознавания PDF</option>
            <option value="doctor_disagrees">Врач не согласен</option>
            <option value="additional_exam_required">Нужно дообследование</option>
            <option value="other">Другое</option>
          </select>
        </label>
      </div>

      <div className="overflow-hidden rounded-xl border border-profpat-border">
        {articles.length === 0 && <div className="p-4 text-sm text-profpat-muted">Модель не предложила статей.</div>}
        {articles.map((article) => (
          <label key={article.article_code} className="flex items-start gap-3 border-b border-profpat-border bg-profpat-secondary px-4 py-3 last:border-b-0">
            <input
              type="checkbox"
              checked={selected.has(article.article_code)}
              onChange={(event) => {
                const next = new Set(selected);
                if (event.target.checked) next.add(article.article_code);
                else next.delete(article.article_code);
                setSelected(next);
              }}
              className="mt-1"
            />
            <span>
              <span className="font-semibold text-profpat-blue">{article.article_code}</span>{" "}
              <span className="text-profpat-text">{article.article_title}</span>
              <span className="ml-2 text-sm text-profpat-muted">{Math.round(article.probability * 100)}%</span>
            </span>
          </label>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="block">
          <span className="app-label">Добавить статью вручную: код</span>
          <input {...register("manual_article_code")} className="app-input mt-1" />
        </label>
        <label className="block">
          <span className="app-label">Название статьи</span>
          <input {...register("manual_article_title")} className="app-input mt-1" />
        </label>
      </div>

      <label className="block">
        <span className="app-label">Комментарий врача</span>
        <textarea {...register("doctor_comment")} className="app-input mt-1 min-h-28" />
      </label>

      <button disabled={formState.isSubmitting} className="app-button">
        Сохранить решение профпатолога
      </button>
    </form>
  );
}
