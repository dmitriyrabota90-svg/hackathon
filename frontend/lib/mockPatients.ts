export type PatientRisk = "high" | "medium" | "low";
export type PatientStatus = "attention" | "contraindications" | "fit";
export type MarkerTone = "green" | "yellow" | "red" | "blue" | "slate";

export type SpecialistCard = {
  name: string;
  icon: string;
  status: string;
  tone: MarkerTone;
};

export type MedicalIndicator = {
  label: string;
  normal: string;
  value: string;
  unit: string;
  tone: "green" | "yellow" | "red";
  level: number;
};

export type MockPatient = {
  id: string;
  fullName: string;
  birthDate: string;
  age: number;
  sex: string;
  snils: string;
  examDate: string;
  organization: string;
  profession: string;
  department: string;
  harmfulFactors: Array<{ label: string; tone: MarkerTone }>;
  risk: PatientRisk;
  status: PatientStatus;
  riskProbability: number;
  predictedFactors: string[];
  mlStatus: string;
  mlExplanation: string[];
  specialists: SpecialistCard[];
  basicIndicators: MedicalIndicator[];
  labIndicators: MedicalIndicator[];
};

export const mockPatients: MockPatient[] = [
  {
    id: "1001",
    fullName: "Иванов Сергей Петрович",
    birthDate: "01.03.1979",
    age: 47,
    sex: "Муж",
    snils: "123-456-789 00",
    examDate: "17.05.2026",
    organization: "ООО «Нефтехим»",
    profession: "Машинист крана",
    department: "Цех №3",
    harmfulFactors: [
      { label: "Бензол/КР", tone: "red" },
      { label: "Шум", tone: "red" },
      { label: "Вибрация", tone: "blue" },
      { label: "Работы на высоте", tone: "blue" },
    ],
    risk: "high",
    status: "attention",
    riskProbability: 0.82,
    predictedFactors: ["6.1", "17", "14"],
    mlStatus: "Требует проверки",
    mlExplanation: [
      "Найдено повышение артериального давления",
      "Есть отклонения у офтальмолога",
      "Факторы присутствуют в направлении",
    ],
    specialists: [
      { name: "Терапевт", icon: "♧", status: "Пройден", tone: "green" },
      { name: "Невролог", icon: "◉", status: "Пройден", tone: "green" },
      { name: "Офтальмолог", icon: "◌", status: "Гипертония II ст.", tone: "red" },
      { name: "Психиатр", icon: "✹", status: "Пройден", tone: "green" },
      { name: "Нарколог", icon: "◇", status: "Пройден", tone: "green" },
      { name: "Отоларинголог", icon: "∿", status: "Снижение слуха", tone: "red" },
      { name: "Рентген", icon: "☁", status: "Без патологий", tone: "slate" },
      { name: "ФЛГ", icon: "⊞", status: "Учтена дата", tone: "slate" },
    ],
    basicIndicators: [
      { label: "АД верхнее", normal: "100–140 мм рт.ст.", value: "158", unit: "мм рт.ст.", tone: "red", level: 92 },
      { label: "АД нижнее", normal: "60–90 мм рт.ст.", value: "98", unit: "мм рт.ст.", tone: "red", level: 86 },
      { label: "Глюкоза крови", normal: "3.9–5.5 ммоль/л", value: "5.1", unit: "ммоль/л", tone: "green", level: 55 },
      { label: "Холестерин общий", normal: "< 5.2 ммоль/л", value: "5.8", unit: "ммоль/л", tone: "yellow", level: 72 },
      { label: "SCORE", normal: "Очень высокий: ≥10%", value: "12.4", unit: "%", tone: "red", level: 96 },
      { label: "ИМТ", normal: "18.5–24.9", value: "27.3", unit: "избыточный", tone: "yellow", level: 68 },
    ],
    labIndicators: [
      { label: "Гемоглобин", normal: "130–170 г/л", value: "148", unit: "г/л", tone: "green", level: 64 },
      { label: "Эритроциты", normal: "4.0–5.5 ×10¹²/л", value: "4.8", unit: "×10¹²/л", tone: "green", level: 60 },
      { label: "Лейкоциты", normal: "4.0–9.0 ×10⁹/л", value: "6.7", unit: "×10⁹/л", tone: "green", level: 62 },
      { label: "Тромбоциты", normal: "180–320 ×10⁹/л", value: "145", unit: "×10⁹/л", tone: "red", level: 42 },
      { label: "СОЭ", normal: "1–10 мм/ч", value: "14", unit: "мм/ч", tone: "yellow", level: 70 },
      { label: "ОАМ белок", normal: "< 0.14 г/л", value: "0.08", unit: "г/л", tone: "green", level: 40 },
    ],
  },
  {
    id: "1002",
    fullName: "Петрова Анна Викторовна",
    birthDate: "12.09.1988",
    age: 37,
    sex: "Жен",
    snils: "234-567-890 11",
    examDate: "16.05.2026",
    organization: "АО «МеталлПром»",
    profession: "Лаборант химического анализа",
    department: "Лаборатория №2",
    harmfulFactors: [
      { label: "Химические факторы", tone: "blue" },
      { label: "Кислоты", tone: "blue" },
    ],
    risk: "low",
    status: "fit",
    riskProbability: 0.18,
    predictedFactors: [],
    mlStatus: "Годен",
    mlExplanation: ["Критичных отклонений не найдено", "Профильные специалисты без патологии"],
    specialists: [
      { name: "Терапевт", icon: "♧", status: "Без патологии", tone: "green" },
      { name: "Невролог", icon: "◉", status: "Пройден", tone: "green" },
      { name: "Офтальмолог", icon: "◌", status: "Без патологии", tone: "green" },
      { name: "Психиатр", icon: "✹", status: "Пройден", tone: "green" },
      { name: "Нарколог", icon: "◇", status: "Пройден", tone: "green" },
      { name: "Отоларинголог", icon: "∿", status: "Без патологии", tone: "green" },
      { name: "Рентген", icon: "☁", status: "Без патологий", tone: "slate" },
      { name: "ФЛГ", icon: "⊞", status: "Учтена дата", tone: "slate" },
    ],
    basicIndicators: [
      { label: "АД верхнее", normal: "100–140 мм рт.ст.", value: "122", unit: "мм рт.ст.", tone: "green", level: 48 },
      { label: "АД нижнее", normal: "60–90 мм рт.ст.", value: "78", unit: "мм рт.ст.", tone: "green", level: 46 },
      { label: "Глюкоза крови", normal: "3.9–5.5 ммоль/л", value: "4.7", unit: "ммоль/л", tone: "green", level: 46 },
      { label: "Холестерин общий", normal: "< 5.2 ммоль/л", value: "4.9", unit: "ммоль/л", tone: "green", level: 52 },
      { label: "SCORE", normal: "Очень высокий: ≥10%", value: "1.8", unit: "%", tone: "green", level: 22 },
      { label: "ИМТ", normal: "18.5–24.9", value: "23.1", unit: "норма", tone: "green", level: 50 },
    ],
    labIndicators: [
      { label: "Гемоглобин", normal: "120–150 г/л", value: "132", unit: "г/л", tone: "green", level: 54 },
      { label: "Эритроциты", normal: "3.8–5.1 ×10¹²/л", value: "4.2", unit: "×10¹²/л", tone: "green", level: 50 },
      { label: "Лейкоциты", normal: "4.0–9.0 ×10⁹/л", value: "5.9", unit: "×10⁹/л", tone: "green", level: 52 },
      { label: "Тромбоциты", normal: "180–320 ×10⁹/л", value: "238", unit: "×10⁹/л", tone: "green", level: 58 },
      { label: "СОЭ", normal: "2–15 мм/ч", value: "8", unit: "мм/ч", tone: "green", level: 44 },
      { label: "ОАМ белок", normal: "< 0.14 г/л", value: "0.02", unit: "г/л", tone: "green", level: 18 },
    ],
  },
  {
    id: "1003",
    fullName: "Сидоров Максим Игоревич",
    birthDate: "24.11.1982",
    age: 43,
    sex: "Муж",
    snils: "345-678-901 22",
    examDate: "15.05.2026",
    organization: "ООО «СтройВысота»",
    profession: "Монтажник-высотник",
    department: "Участок №5",
    harmfulFactors: [
      { label: "Работы на высоте", tone: "red" },
      { label: "Шум", tone: "blue" },
      { label: "Вибрация", tone: "blue" },
    ],
    risk: "medium",
    status: "contraindications",
    riskProbability: 0.64,
    predictedFactors: ["6.1"],
    mlStatus: "Есть риск",
    mlExplanation: ["Пограничные показатели давления", "Фактор 6.1 присутствует в направлении"],
    specialists: [
      { name: "Терапевт", icon: "♧", status: "Контроль АД", tone: "yellow" },
      { name: "Невролог", icon: "◉", status: "Пройден", tone: "green" },
      { name: "Офтальмолог", icon: "◌", status: "Без патологии", tone: "green" },
      { name: "Психиатр", icon: "✹", status: "Пройден", tone: "green" },
      { name: "Нарколог", icon: "◇", status: "Пройден", tone: "green" },
      { name: "Отоларинголог", icon: "∿", status: "Без патологии", tone: "green" },
      { name: "Рентген", icon: "☁", status: "Без патологий", tone: "slate" },
      { name: "ФЛГ", icon: "⊞", status: "Учтена дата", tone: "slate" },
    ],
    basicIndicators: [
      { label: "АД верхнее", normal: "100–140 мм рт.ст.", value: "142", unit: "мм рт.ст.", tone: "yellow", level: 74 },
      { label: "АД нижнее", normal: "60–90 мм рт.ст.", value: "88", unit: "мм рт.ст.", tone: "green", level: 62 },
      { label: "Глюкоза крови", normal: "3.9–5.5 ммоль/л", value: "5.4", unit: "ммоль/л", tone: "green", level: 63 },
      { label: "Холестерин общий", normal: "< 5.2 ммоль/л", value: "5.4", unit: "ммоль/л", tone: "yellow", level: 66 },
      { label: "SCORE", normal: "Очень высокий: ≥10%", value: "6.2", unit: "%", tone: "yellow", level: 60 },
      { label: "ИМТ", normal: "18.5–24.9", value: "25.8", unit: "погранично", tone: "yellow", level: 62 },
    ],
    labIndicators: [
      { label: "Гемоглобин", normal: "130–170 г/л", value: "151", unit: "г/л", tone: "green", level: 66 },
      { label: "Эритроциты", normal: "4.0–5.5 ×10¹²/л", value: "5.0", unit: "×10¹²/л", tone: "green", level: 66 },
      { label: "Лейкоциты", normal: "4.0–9.0 ×10⁹/л", value: "7.2", unit: "×10⁹/л", tone: "green", level: 64 },
      { label: "Тромбоциты", normal: "180–320 ×10⁹/л", value: "192", unit: "×10⁹/л", tone: "green", level: 44 },
      { label: "СОЭ", normal: "1–10 мм/ч", value: "11", unit: "мм/ч", tone: "yellow", level: 56 },
      { label: "ОАМ белок", normal: "< 0.14 г/л", value: "0.05", unit: "г/л", tone: "green", level: 30 },
    ],
  },
];

export function getPatientById(id: string) {
  return mockPatients.find((patient) => patient.id === id);
}
