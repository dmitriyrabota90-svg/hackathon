"use client";

import { useEffect, useMemo, useState } from "react";
import { AuditTable } from "@/components/tables/AuditTable";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { listAudit } from "@/lib/api";
import { AuditLogItem } from "@/lib/types";

export default function AuditPage() {
  const [rows, setRows] = useState<AuditLogItem[]>([]);
  const [action, setAction] = useState("");
  const [entityType, setEntityType] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      setRows(await listAudit({ action: action || undefined, entity_type: entityType || undefined }));
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить аудит.");
    }
  }

  useEffect(() => {
    void load();
  }, []);

  const actions = useMemo(() => Array.from(new Set(rows.map((row) => row.action))).sort(), [rows]);
  const entityTypes = useMemo(() => Array.from(new Set(rows.map((row) => row.entity_type))).sort(), [rows]);
  const failed = rows.filter((row) => row.action.includes("failed")).length;
  const decisions = rows.filter((row) => row.action === "doctor_decision_created").length;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Аудит"
        description="Append-only журнал действий: загрузки, распознавание, ручные правки, ML-запуски и решения врача."
      />

      <div className="grid gap-4 md:grid-cols-4">
        <StatCard label="События" value={rows.length} description="В текущей выборке" icon="≡" accent="blue" />
        <StatCard label="Ошибки" value={failed} description="parse/ml failed" icon="!" accent={failed > 0 ? "red" : "green"} />
        <StatCard label="Решения врача" value={decisions} description="doctor_decision_created" icon="✓" accent="green" />
        <StatCard label="Entity types" value={entityTypes.length} description="Типы объектов" icon="◇" accent="purple" />
      </div>

      <section className="app-card p-4">
        <div className="grid gap-3 md:grid-cols-[1fr_1fr_auto]">
          <select value={action} onChange={(event) => setAction(event.target.value)} className="app-input">
            <option value="">Все действия</option>
            {actions.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
          <select value={entityType} onChange={(event) => setEntityType(event.target.value)} className="app-input">
            <option value="">Все entity</option>
            {entityTypes.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
          <button onClick={load} className="app-button">Применить</button>
        </div>
      </section>

      {error && <div className="app-card border-profpat-red/30 bg-profpat-red/10 p-4 text-sm text-profpat-red">{error}</div>}
      <AuditTable rows={rows} />
    </div>
  );
}
