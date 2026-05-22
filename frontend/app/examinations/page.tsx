"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ExaminationsTable } from "@/components/tables/ExaminationsTable";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { listExaminations } from "@/lib/api";
import { ExaminationListItem } from "@/lib/types";

export default function ExaminationsPage() {
  const [rows, setRows] = useState<ExaminationListItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listExaminations()
      .then(setRows)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Не удалось загрузить обследования."));
  }, []);

  const stats = useMemo(() => ({
    total: rows.length,
    complete: rows.filter((row) => row.data_status === "complete").length,
    manual: rows.filter((row) => row.data_status === "requires_manual_input").length,
    decisions: rows.filter((row) => row.decision_status !== "not_saved").length,
  }), [rows]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Обследования"
        description="Последние загруженные профосмотры, статусы данных, ML-рекомендаций и финальных решений врача."
        actions={<Link href="/upload" className="app-button">Загрузить данные</Link>}
      />
      {error && <div className="app-card border-profpat-red/30 bg-profpat-red/10 p-4 text-sm text-profpat-red">{error}</div>}
      <div className="grid gap-4 md:grid-cols-4">
        <StatCard label="Всего" value={stats.total} description="Обследований" icon="▤" accent="blue" />
        <StatCard label="Данные полные" value={stats.complete} description="Готовы к ML" icon="✓" accent="green" />
        <StatCard label="Нужен ввод" value={stats.manual} description="Missing fields" icon="!" accent="red" />
        <StatCard label="Решения" value={stats.decisions} description="Сохранены врачом" icon="§" accent="purple" />
      </div>
      <ExaminationsTable rows={rows} />
    </div>
  );
}
