import { z } from "zod";

const optionalText = z.string().optional();

export const manualFieldsSchema = z.object({
  age: optionalText,
  sex: z.string().optional(),
  profession: z.string().optional(),
  work_experience_years: optionalText,
  harmful_factors: z.string().optional(),
  blood_pressure_systolic: optionalText,
  blood_pressure_diastolic: optionalText,
  glucose: optionalText,
  cholesterol: optionalText,
  hearing_loss: z.string().optional(),
  vision_status: z.string().optional(),
  neurologist_conclusion: z.string().optional(),
  psychiatrist_conclusion: z.string().optional(),
  narcologist_conclusion: z.string().optional(),
  lab_abnormalities: z.string().optional(),
  diagnosis_codes: z.string().optional(),
});

export type ManualFieldsFormValues = z.input<typeof manualFieldsSchema>;

export const doctorDecisionSchema = z.object({
  final_status: z.enum(["fit", "not_fit", "needs_additional_exam", "unclear"]),
  correction_reason: z
    .enum(["model_wrong_article", "missing_data", "bad_pdf_recognition", "doctor_disagrees", "additional_exam_required", "other"])
    .optional(),
  doctor_comment: z.string().optional(),
  manual_article_code: z.string().optional(),
  manual_article_title: z.string().optional(),
});

export type DoctorDecisionFormValues = z.input<typeof doctorDecisionSchema>;

export function splitTextList(value: string | undefined): string[] {
  if (!value) return [];
  return value
    .replaceAll(",", ";")
    .split(";")
    .map((item) => item.trim())
    .filter(Boolean);
}
