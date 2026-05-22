"use client";

import { useMemo, useState } from "react";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { OpenPatientLink, PatientListRisk, statusLabel } from "@/components/patients/PatientVisuals";
import { StatusBadge } from "@/components/StatusBadge";
import { mockPatients, PatientStatus } from "@/lib/mockPatients";

type StatusFilter = "all" | PatientStatus;

export default function PatientsPage() {
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<StatusFilter>("all");
  const [sortByRisk, setSortByRisk] = useState(true);

  const rows = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    return mockPatients
      .filter((patient) => {
        const matchesQuery = !normalized || patient.fullName.toLowerCase().includes(normalized) || patient.id.includes(normalized);
        const matchesStatus = status === "all" || patient.status === status;
        return matchesQuery && matchesStatus;
      })
      .sort((a, b) => sortByRisk ? b.riskProbability - a.riskProbability : a.fullName.localeCompare(b.fullName, "ru"));
  }, [query, status, sortByRisk]);

  const attention = mockPatients.filter((patient) => patient.status === "attention").length;
  const contraindications = mockPatients.filter((patient) => patient.status === "contraindications").length;
  const fit = mockPatients.filter((patient) => patient.status === "fit").length;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Пациенты"
        description="Рабочий список пациентов и профосмотров. Откройте карточку, чтобы увидеть вредные факторы, показатели, заключения врачей и ML-рекомендацию."
      />

      <div className="grid gap-4 md:grid-cols-4">
        <StatCard label="Пациенты" value={mockPatients.length} description="В демонстрационном списке" icon="●" accent="blue" />
        <StatCard label="Требуют внимания" value={attention} description="Нужна проверка врача" icon="!" accent="orange" />
        <StatCard label="Есть риск" value={contraindications} description="Возможные противопоказания" icon="⚠" accent="red" />
        <StatCard label="Годен" value={fit} description="Критичных сигналов нет" icon="✓" accent="green" />
      </div>

      <section className="app-card p-4">
        <div className="grid gap-3 lg:grid-cols-[1fr_220px_180px]">
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            className="app-input"
            placeholder="Поиск по ФИО или ID"
          />
          <select value={status} onChange={(event) => setStatus(event.target.value as StatusFilter)} className="app-input">
            <option value="all">Все статусы</option>
            <option value="attention">Требует внимания</option>
            <option value="contraindications">Есть противопоказания</option>
            <option value="fit">Годен</option>
          </select>
          <button type="button" onClick={() => setSortByRisk((value) => !value)} className="app-button-secondary">
            {sortByRisk ? "Сортировка: риск" : "Сортировка: ФИО"}
          </button>
        </div>
      </section>

      <section className="overflow-hidden rounded-xl border border-profpat-border bg-profpat-card">
        <div className="overflow-x-auto">
          <table className="app-table min-w-[980px]">
            <thead>
              <tr>
                <th>ID</th>
                <th>ФИО</th>
                <th>Дата осмотра</th>
                <th>Профессия</th>
                <th>Риск</th>
                <th>Статус</th>
                <th>Факторов</th>
                <th>Действие</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((patient) => (
                <tr key={patient.id}>
                  <td className="font-semibold text-profpat-muted">#{patient.id}</td>
                  <td className="font-semibold text-profpat-text">{patient.fullName}</td>
                  <td className="text-profpat-muted">{patient.examDate}</td>
                  <td className="max-w-[220px] truncate">{patient.profession}</td>
                  <td><PatientListRisk patient={patient} /></td>
                  <td>
                    <StatusBadge tone={patient.status === "fit" ? "green" : patient.status === "attention" ? "yellow" : "red"}>
                      {statusLabel(patient.status)}
                    </StatusBadge>
                  </td>
                  <td>{patient.harmfulFactors.length}</td>
                  <td><OpenPatientLink id={patient.id} /></td>
                </tr>
              ))}
              {rows.length === 0 && (
                <tr>
                  <td colSpan={8} className="text-center text-profpat-muted">Пациенты не найдены.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
