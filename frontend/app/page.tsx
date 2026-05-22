"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { InfoCard } from "@/components/ui/InfoCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { listAudit, listExaminations } from "@/lib/api";
import { AuditLogItem, ExaminationListItem } from "@/lib/types";
import { mockPatients } from "@/lib/mockPatients";

export default function HomePage() {
  const [examinations, setExaminations] = useState<ExaminationListItem[]>([]);
  const [audit, setAudit] = useState<AuditLogItem[]>([]);
  const [apiWarning, setApiWarning] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([listExaminations(), listAudit()])
      .then(([nextExaminations, nextAudit]) => {
        setExaminations(nextExaminations);
        setAudit(nextAudit);
      })
      .catch(() => setApiWarning("API недоступен: показываем демо-статистику рабочего места."));
  }, []);

  const stats = useMemo(() => {
    const total = Math.max(examinations.length, mockPatients.length);
    const ready = examinations.length > 0 ? examinations.filter((row) => row.data_status === "complete" || row.data_status === "ready_for_ml").length : 2;
    const predictions = examinations.length > 0 ? examinations.filter((row) => row.ml_status !== "not_started").length : 2;
    const attention = examinations.length > 0 ? examinations.filter((row) => row.data_status !== "complete" || row.decision_status === "unclear").length : 2;
    return { total, ready, predictions, attention };
  }, [examinations]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Рабочий стол профпатолога"
        description="Быстрый обзор профосмотров, пациентов с риском, готовности данных к ML и последних действий в системе."
        actions={
          <>
            <Link href="/patients" className="app-button">Открыть пациентов</Link>
            <Link href="/upload" className="app-button-secondary">Загрузить данные</Link>
          </>
        }
      />

      {apiWarning && <div className="app-card border-profpat-orange/30 bg-profpat-orange/10 p-4 text-sm text-profpat-orange">{apiWarning}</div>}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        <StatCard label="Обследования" value={stats.total} description="Загружено в контур" icon="▤" accent="blue" />
        <StatCard label="Готовы к ML" value={stats.ready} description="Признаки заполнены" icon="✓" accent="green" />
        <StatCard label="Требуют внимания" value={stats.attention} description="Проверить врачу" icon="!" accent="orange" />
        <StatCard label="ML-рекомендации" value={stats.predictions} description="Есть подсказки модели" icon="◇" accent="purple" />
        <StatCard label="Пациенты" value={mockPatients.length} description="Доступны карточки" icon="●" accent="blue" />
      </div>

      <section className="app-card overflow-hidden p-0">
        <div className="grid lg:grid-cols-[1fr_360px]">
          <div className="p-6">
            <div className="text-xs font-semibold uppercase tracking-[0.16em] text-profpat-blue">Приоритетный пациент</div>
            <h3 className="mt-2 text-2xl font-black text-profpat-text">{mockPatients[0].fullName}</h3>
            <p className="mt-2 text-sm text-profpat-muted">
              {mockPatients[0].profession} · {mockPatients[0].department} · риск {Math.round(mockPatients[0].riskProbability * 100)}%
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {mockPatients[0].harmfulFactors.map((factor) => (
                <span key={factor.label} className={`rounded-lg border px-3 py-1 text-xs font-semibold ${
                  factor.tone === "red"
                    ? "border-profpat-red/30 bg-profpat-red/10 text-profpat-red"
                    : "border-profpat-blue/30 bg-profpat-blue/10 text-profpat-blue"
                }`}>
                  {factor.label}
                </span>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap gap-3">
              <Link href="/patients/1001" className="app-button">Открыть карточку пациента</Link>
              <Link href="/patients" className="app-button-secondary">Все пациенты</Link>
            </div>
          </div>
          <div className="border-t border-profpat-border bg-profpat-secondary p-6 lg:border-l lg:border-t-0">
            <h4 className="font-semibold text-profpat-text">Что видно врачу</h4>
            <ul className="mt-4 space-y-3 text-sm text-profpat-muted">
              <li>• вредные факторы из направления;</li>
              <li>• статусы профильных специалистов;</li>
              <li>• базовые и лабораторные показатели;</li>
              <li>• ML-рекомендация и причины риска.</li>
            </ul>
          </div>
        </div>
      </section>

      <div className="grid gap-5 lg:grid-cols-3">
        <InfoCard title="Загрузка данных" icon="↑">
          CSV или PDF сохраняются в системе, после чего parser извлекает поля и предупреждения.
        </InfoCard>
        <InfoCard title="Проверка признаков" icon="≡">
          Validator показывает missing fields и поля с низкой уверенностью перед запуском ML-модели.
        </InfoCard>
        <InfoCard title="Решение профпатолога" icon="✓">
          Модель предлагает риск и факторы, а врач подтверждает, меняет или отклоняет результат.
        </InfoCard>
      </div>

      <section className="app-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-semibold text-profpat-text">Последние события</h3>
          <Link href="/audit" className="text-sm font-semibold text-profpat-blue hover:text-blue-300">Открыть аудит</Link>
        </div>
        <div className="space-y-3">
          {audit.slice(0, 4).map((row) => (
            <div key={row.id} className="flex items-center justify-between gap-4 rounded-lg border border-profpat-border bg-profpat-secondary px-4 py-3">
              <div>
                <div className="text-sm font-medium text-profpat-text">{row.action}</div>
                <div className="text-xs text-profpat-muted">{row.comment ?? `${row.entity_type} #${row.entity_id}`}</div>
              </div>
              <div className="text-xs text-profpat-muted">{new Date(row.created_at).toLocaleString("ru-RU")}</div>
            </div>
          ))}
          {audit.length === 0 && <div className="rounded-lg border border-dashed border-profpat-border p-4 text-sm text-profpat-muted">Событий пока нет. Начните с загрузки CSV/PDF или откройте карточку пациента.</div>}
        </div>
      </section>
    </div>
  );
}
