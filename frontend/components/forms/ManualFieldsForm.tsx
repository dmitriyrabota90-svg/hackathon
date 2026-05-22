"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { manualFieldsSchema, ManualFieldsFormValues, splitTextList } from "@/lib/validation";

const fields: Array<{ name: keyof ManualFieldsFormValues; label: string; hint?: string; textarea?: boolean }> = [
  { name: "age", label: "Возраст" },
  { name: "sex", label: "Пол" },
  { name: "profession", label: "Профессия" },
  { name: "work_experience_years", label: "Стаж, лет" },
  { name: "harmful_factors", label: "Вредные факторы", hint: "Список через запятую или с новой строки", textarea: true },
  { name: "blood_pressure_systolic", label: "АД систолическое" },
  { name: "blood_pressure_diastolic", label: "АД диастолическое" },
  { name: "glucose", label: "Глюкоза" },
  { name: "cholesterol", label: "Холестерин" },
  { name: "hearing_loss", label: "Снижение слуха" },
  { name: "vision_status", label: "Зрение" },
  { name: "neurologist_conclusion", label: "Невролог", textarea: true },
  { name: "psychiatrist_conclusion", label: "Психиатр", textarea: true },
  { name: "narcologist_conclusion", label: "Нарколог", textarea: true },
  { name: "lab_abnormalities", label: "Лабораторные отклонения", textarea: true },
  { name: "diagnosis_codes", label: "Коды диагнозов", hint: "МКБ-коды через запятую или с новой строки", textarea: true },
];

function preparePayload(values: ManualFieldsFormValues): Record<string, unknown> {
  const parsed = manualFieldsSchema.parse(values);
  const payload: Record<string, unknown> = {};
  const numberFields = new Set([
    "age",
    "work_experience_years",
    "blood_pressure_systolic",
    "blood_pressure_diastolic",
    "glucose",
    "cholesterol",
  ]);
  for (const [key, value] of Object.entries(parsed)) {
    if (value === undefined || value === "") continue;
    if (["harmful_factors", "lab_abnormalities", "diagnosis_codes"].includes(key)) {
      payload[key] = splitTextList(String(value));
    } else if (numberFields.has(key)) {
      const number = Number(value);
      if (Number.isFinite(number)) payload[key] = number;
    } else if (key === "hearing_loss") {
      payload[key] = ["true", "1", "да", "есть"].includes(String(value).toLowerCase());
    } else {
      payload[key] = value;
    }
  }
  return payload;
}

export function ManualFieldsForm({ onSubmit }: { onSubmit: (fields: Record<string, unknown>) => Promise<void> }) {
  const { register, handleSubmit, formState } = useForm<ManualFieldsFormValues>({
    resolver: zodResolver(manualFieldsSchema),
  });

  return (
    <form
      className="grid gap-4 md:grid-cols-2"
      onSubmit={handleSubmit(async (values) => {
        await onSubmit(preparePayload(values));
      })}
    >
      {fields.map((field) => (
        <label key={field.name} className="block">
          <span className="app-label">{field.label}</span>
          {field.textarea ? (
            <textarea {...register(field.name)} className="app-input mt-1 min-h-24 resize-y" />
          ) : (
            <input {...register(field.name)} className="app-input mt-1" />
          )}
          {field.hint && <span className="mt-1 block text-xs text-profpat-muted">{field.hint}</span>}
        </label>
      ))}
      <div className="md:col-span-2">
        <button disabled={formState.isSubmitting} className="app-button">
          Сохранить ручные поля
        </button>
      </div>
    </form>
  );
}
