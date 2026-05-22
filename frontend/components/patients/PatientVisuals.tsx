import Link from "next/link";
import { StatusBadge, BadgeTone } from "@/components/StatusBadge";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { MedicalIndicator, MockPatient, PatientRisk, PatientStatus, MarkerTone } from "@/lib/mockPatients";

const factorTone: Record<MarkerTone, string> = {
  green: "border-profpat-green/30 bg-profpat-green/10 text-profpat-green",
  yellow: "border-profpat-orange/30 bg-profpat-orange/10 text-profpat-orange",
  red: "border-profpat-red/30 bg-profpat-red/10 text-profpat-red",
  blue: "border-profpat-blue/30 bg-profpat-blue/10 text-profpat-blue",
  slate: "border-profpat-border bg-profpat-secondary text-profpat-muted",
};

const indicatorColor = {
  green: "bg-profpat-green text-profpat-green",
  yellow: "bg-profpat-orange text-profpat-orange",
  red: "bg-profpat-red text-profpat-red",
};

export function riskTone(risk: PatientRisk): BadgeTone {
  if (risk === "high") return "red";
  if (risk === "medium") return "yellow";
  return "green";
}

export function statusLabel(status: PatientStatus) {
  if (status === "attention") return "Требует внимания";
  if (status === "contraindications") return "Есть противопоказания";
  return "Годен";
}

export function PatientFactorBadges({ patient }: { patient: MockPatient }) {
  return (
    <div className="flex flex-wrap gap-2">
      {patient.harmfulFactors.map((factor) => (
        <span key={factor.label} className={`rounded-lg border px-3 py-1 text-xs font-semibold ${factorTone[factor.tone]}`}>
          {factor.tone === "red" ? "⚠ " : ""}{factor.label}
        </span>
      ))}
    </div>
  );
}

export function PatientHeaderCard({ patient }: { patient: MockPatient }) {
  return (
    <section className="app-card p-6">
      <div className="flex flex-col gap-5 xl:flex-row xl:items-start xl:justify-between">
        <div className="flex min-w-0 gap-4">
          <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-profpat-blue to-blue-700 text-2xl font-black text-white shadow-lg shadow-profpat-blue/20">
            {patient.fullName.split(" ").slice(0, 2).map((part) => part[0]).join("")}
          </div>
          <div className="min-w-0">
            <div className="text-xs font-semibold uppercase tracking-[0.16em] text-profpat-muted">Карточка пациента</div>
            <h2 className="mt-1 text-2xl font-black tracking-tight text-profpat-text">{patient.fullName}</h2>
            <p className="mt-2 text-sm text-profpat-muted">
              {patient.birthDate} ({patient.age} лет) · {patient.sex} · СНИЛС: {patient.snils}
            </p>
            <div className="mt-3">
              <PatientFactorBadges patient={patient} />
            </div>
          </div>
        </div>
        <div className="text-left xl:text-right">
          <div className="text-sm text-profpat-muted">{patient.organization}</div>
          <div className="mt-1 text-xl font-bold text-profpat-text">{patient.profession}</div>
          <div className="mt-1 text-sm text-profpat-muted">Подразделение: {patient.department}</div>
          <div className="mt-3 flex flex-wrap gap-2 xl:justify-end">
            <StatusBadge tone={riskTone(patient.risk)}>Риск: {Math.round(patient.riskProbability * 100)}%</StatusBadge>
            <StatusBadge tone={patient.status === "fit" ? "green" : patient.status === "attention" ? "yellow" : "red"}>{statusLabel(patient.status)}</StatusBadge>
          </div>
        </div>
      </div>
    </section>
  );
}

export function SpecialistGrid({ patient }: { patient: MockPatient }) {
  return (
    <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {patient.specialists.map((specialist) => (
        <div
          key={specialist.name}
          className={`rounded-2xl border p-6 text-center ${
            specialist.tone === "red"
              ? "border-profpat-red/40 bg-profpat-red/10"
              : specialist.tone === "yellow"
                ? "border-profpat-orange/40 bg-profpat-orange/10"
                : specialist.tone === "green"
                  ? "border-profpat-green/30 bg-profpat-green/10"
                  : "border-profpat-border bg-profpat-card"
          }`}
        >
          <div className={`mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-profpat-secondary text-2xl ${
            specialist.tone === "red" ? "text-profpat-red" : specialist.tone === "yellow" ? "text-profpat-orange" : "text-profpat-blue"
          }`}>
            {specialist.icon}
          </div>
          <div className="mt-4 font-bold text-profpat-text">{specialist.name}</div>
          <div className={`mt-2 text-sm font-semibold ${
            specialist.tone === "red" ? "text-profpat-red" : specialist.tone === "yellow" ? "text-profpat-orange" : specialist.tone === "green" ? "text-profpat-green" : "text-profpat-muted"
          }`}>
            {specialist.tone === "red" ? "⚠ " : specialist.tone === "green" ? "✓ " : ""}{specialist.status}
          </div>
        </div>
      ))}
    </section>
  );
}

export function IndicatorList({ title, icon, items }: { title: string; icon: string; items: MedicalIndicator[] }) {
  return (
    <section className="app-card p-5">
      <h3 className="mb-5 flex items-center gap-2 font-bold text-profpat-text">
        <span className="text-profpat-blue">{icon}</span>
        {title}
      </h3>
      <div className="space-y-1">
        {items.map((item) => (
          <div key={item.label} className="grid grid-cols-[minmax(0,1fr)_auto_120px] items-center gap-4 border-b border-profpat-border/60 py-3 last:border-b-0">
            <div className="min-w-0">
              <div className="font-medium text-profpat-muted">{item.label}</div>
              <div className="mt-1 text-xs text-profpat-muted/75">Норма: {item.normal}</div>
            </div>
            <div className={`text-right text-lg font-black ${indicatorColor[item.tone].split(" ")[1]}`}>
              {item.value} <span className="text-xs font-semibold">{item.unit}</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-profpat-secondary">
              <div className={`h-full rounded-full ${indicatorColor[item.tone].split(" ")[0]}`} style={{ width: `${item.level}%` }} />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export function MlRecommendationCard({ patient }: { patient: MockPatient }) {
  return (
    <section className="app-card border-profpat-blue/30 p-5">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <div className="text-xs font-semibold uppercase tracking-[0.16em] text-profpat-blue">ML-рекомендация</div>
          <h3 className="mt-2 text-xl font-bold text-profpat-text">{patient.mlStatus}</h3>
          <p className="mt-2 text-sm leading-6 text-profpat-muted">Финальное решение принимает врач. Модель показывает только предварительную подсказку.</p>
        </div>
        <StatusBadge tone={riskTone(patient.risk)}>{Math.round(patient.riskProbability * 100)}% вероятность</StatusBadge>
      </div>
      <div className="mt-5">
        <ProgressBar value={patient.riskProbability} />
      </div>
      <div className="mt-5 grid gap-4 lg:grid-cols-[220px_1fr]">
        <div>
          <div className="text-sm font-semibold text-profpat-text">Предполагаемые факторы</div>
          <div className="mt-3 flex flex-wrap gap-2">
            {patient.predictedFactors.length > 0 ? patient.predictedFactors.map((factor) => (
              <span key={factor} className="rounded-lg border border-profpat-blue/30 bg-profpat-blue/10 px-3 py-1 text-sm font-bold text-profpat-blue">{factor}</span>
            )) : <span className="text-sm text-profpat-muted">Факторы не предложены</span>}
          </div>
        </div>
        <div>
          <div className="text-sm font-semibold text-profpat-text">Объяснение</div>
          <ul className="mt-3 space-y-2 text-sm text-profpat-muted">
            {patient.mlExplanation.map((reason) => <li key={reason} className="flex gap-2"><span className="text-profpat-green">✓</span><span>{reason}</span></li>)}
          </ul>
        </div>
      </div>
      <div className="mt-5 flex flex-wrap gap-3">
        <button className="app-button" type="button">Подтвердить решение</button>
        <button className="app-button-secondary" type="button">Изменить факторы</button>
        <button className="app-button-secondary border-profpat-red/30 text-profpat-red" type="button">Отклонить рекомендацию</button>
      </div>
    </section>
  );
}

export function PatientListRisk({ patient }: { patient: MockPatient }) {
  return (
    <div className="flex items-center gap-3">
      <div className="h-2 w-24 overflow-hidden rounded-full bg-profpat-secondary">
        <div className={`h-full ${patient.risk === "high" ? "bg-profpat-red" : patient.risk === "medium" ? "bg-profpat-orange" : "bg-profpat-green"}`} style={{ width: `${Math.round(patient.riskProbability * 100)}%` }} />
      </div>
      <StatusBadge tone={riskTone(patient.risk)}>{Math.round(patient.riskProbability * 100)}%</StatusBadge>
    </div>
  );
}

export function OpenPatientLink({ id }: { id: string }) {
  return <Link href={`/patients/${id}`} className="text-sm font-semibold text-profpat-blue hover:text-blue-300">Открыть</Link>;
}
