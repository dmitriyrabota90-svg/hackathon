import {
  ApiErrorDetail,
  AuditLogItem,
  DoctorDecisionPayload,
  ExaminationListItem,
  ExtractedData,
  Prediction,
  UploadedFile,
  UploadResponse,
} from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

export class ApiError extends Error {
  statusCode: number;
  detail: ApiErrorDetail | string;

  constructor(statusCode: number, detail: ApiErrorDetail | string) {
    const message = typeof detail === "string" ? detail : detail.message ?? detail.status ?? `API error ${statusCode}`;
    super(message);
    this.statusCode = statusCode;
    this.detail = detail;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init);
  if (!response.ok) {
    const text = await response.text();
    try {
      throw new ApiError(response.status, JSON.parse(text) as ApiErrorDetail);
    } catch (error) {
      if (error instanceof ApiError) throw error;
      throw new ApiError(response.status, text || `API error ${response.status}`);
    }
  }
  return response.json() as Promise<T>;
}

export async function uploadFile(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const endpoint = file.name.toLowerCase().endsWith(".pdf") ? "/uploads/pdf" : "/uploads/csv";
  return request<UploadResponse>(endpoint, { method: "POST", body: form });
}

export async function getUpload(uploadId: number): Promise<UploadedFile> {
  return request<UploadedFile>(`/uploads/${uploadId}`);
}

export async function getExtractedData(uploadId: number): Promise<ExtractedData[]> {
  return request<ExtractedData[]>(`/uploads/${uploadId}/extracted-data`);
}

export async function saveManualFields(uploadId: number, fields: Record<string, unknown>): Promise<ExtractedData> {
  return request<ExtractedData>(`/uploads/${uploadId}/manual-fields`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fields, user_display_name: "Профпатолог MVP" }),
  });
}

export async function runPrediction(examinationId: number): Promise<Prediction> {
  return request<Prediction>(`/ml/predict/${examinationId}`, { method: "POST" });
}

export async function getPrediction(predictionId: number): Promise<Prediction> {
  return request<Prediction>(`/predictions/${predictionId}`);
}

export async function saveDoctorDecision(payload: DoctorDecisionPayload) {
  return request("/doctor-decisions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function listExaminations(): Promise<ExaminationListItem[]> {
  return request<ExaminationListItem[]>("/examinations");
}

export async function listAudit(filters?: { action?: string; entity_type?: string }): Promise<AuditLogItem[]> {
  const params = new URLSearchParams();
  if (filters?.action) params.set("action", filters.action);
  if (filters?.entity_type) params.set("entity_type", filters.entity_type);
  const suffix = params.toString() ? `?${params.toString()}` : "";
  return request<AuditLogItem[]>(`/audit${suffix}`);
}

export async function getExaminationHistory(examinationId: number): Promise<AuditLogItem[]> {
  return request<AuditLogItem[]>(`/examinations/${examinationId}/history`);
}
