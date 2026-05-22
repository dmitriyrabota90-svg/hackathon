import Link from "next/link";
import { notFound } from "next/navigation";
import {
  IndicatorList,
  MlRecommendationCard,
  PatientHeaderCard,
  SpecialistGrid,
} from "@/components/patients/PatientVisuals";
import { PageHeader } from "@/components/ui/PageHeader";
import { getPatientById } from "@/lib/mockPatients";

export default async function PatientCardPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const patient = getPatientById(id);
  if (!patient) notFound();

  return (
    <div className="space-y-6">
      <PageHeader
        title="Карточка пациента"
        description="Профосмотр 2026 · приказ Минздрава №29н · медицинские показатели и ML-подсказка для профпатолога."
        actions={<Link href="/patients" className="app-button-secondary">К списку пациентов</Link>}
      />

      <PatientHeaderCard patient={patient} />
      <SpecialistGrid patient={patient} />

      <div className="grid gap-6 xl:grid-cols-2">
        <IndicatorList title="Базовые показатели" icon="▣" items={patient.basicIndicators} />
        <IndicatorList title="Лабораторные показатели (ОАК)" icon="●" items={patient.labIndicators} />
      </div>

      <MlRecommendationCard patient={patient} />
    </div>
  );
}
