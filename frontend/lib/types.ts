export type UploadResponse = {
  upload_id: number;
  parse_status: string;
  warnings: string[];
  extracted_data_ids: number[];
};

export type UploadedFile = {
  id: number;
  original_filename: string;
  file_type: string;
  parse_status: string;
  warnings: string[];
  raw_text: string | null;
  raw_data: Record<string, unknown> | null;
  created_at: string;
};

export type ExtractedData = {
  id: number;
  upload_id: number;
  examination_id: number | null;
  extracted_fields: Record<string, unknown>;
  missing_required_fields: string[];
  low_confidence_fields: string[];
  warnings: string[];
  is_complete: boolean;
  created_at: string;
};

export type PredictedArticle = {
  id?: number;
  article_code: string;
  article_title: string;
  probability: number;
  confidence: string;
  evidence: string[];
};

export type Prediction = {
  prediction_id: number;
  model_version: string;
  status: string;
  predicted_articles: PredictedArticle[];
  warnings: string[];
  patient?: {
    id: number;
    full_name: string | null;
    age: number | null;
    sex: string | null;
    snils: string | null;
  } | null;
  examination?: {
    id: number;
    profession: string | null;
    organization: string | null;
    department: string | null;
    work_experience_years: number | null;
    harmful_factors: string | null;
    status: string | null;
  } | null;
};

export type ApiErrorDetail = {
  status?: string;
  message?: string;
  missing_required_fields?: string[];
  low_confidence_fields?: string[];
  warnings?: string[];
};

export type DecisionArticleInput = {
  article_code: string;
  article_title: string;
  comment?: string;
};

export type DoctorDecisionPayload = {
  prediction_id: number;
  examination_id: number;
  final_status: string;
  selected_articles: DecisionArticleInput[];
  added_manual_articles: DecisionArticleInput[];
  doctor_comment?: string;
  correction_reason?: string;
  user_display_name?: string;
};

export type ExaminationListItem = {
  id: number;
  patient_full_name: string | null;
  patient_age: number | null;
  profession: string | null;
  harmful_factors: string | null;
  data_status: string;
  ml_status: string;
  decision_status: string;
  created_at: string;
};

export type AuditLogItem = {
  id: number;
  entity_type: string;
  entity_id: number;
  action: string;
  old_value: unknown | null;
  new_value: unknown | null;
  user_display_name: string | null;
  comment: string | null;
  created_at: string;
};
