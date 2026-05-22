from typing import Literal

from pydantic import BaseModel


FeatureType = Literal["string", "number", "boolean", "list"]
SourcePriority = Literal["csv", "pdf", "manual"]


class FeatureRequirement(BaseModel):
    name: str
    title_ru: str
    type: FeatureType
    required: bool
    source_priority: list[SourcePriority]
    description: str


FEATURE_REQUIREMENTS: list[FeatureRequirement] = [
    FeatureRequirement(name="age", title_ru="Возраст", type="number", required=True, source_priority=["csv", "pdf", "manual"], description="Возраст пациента на дату профосмотра."),
    FeatureRequirement(name="sex", title_ru="Пол", type="string", required=True, source_priority=["csv", "pdf", "manual"], description="Пол пациента."),
    FeatureRequirement(name="profession", title_ru="Профессия", type="string", required=True, source_priority=["csv", "manual", "pdf"], description="Должность или профессия работника."),
    FeatureRequirement(name="work_experience_years", title_ru="Стаж работы", type="number", required=False, source_priority=["csv", "manual", "pdf"], description="Стаж работы во вредных условиях, лет."),
    FeatureRequirement(name="harmful_factors", title_ru="Вредные факторы", type="list", required=True, source_priority=["csv", "pdf", "manual"], description="Назначенные вредные факторы профосмотра."),
    FeatureRequirement(name="blood_pressure_systolic", title_ru="Систолическое АД", type="number", required=False, source_priority=["csv", "manual", "pdf"], description="Систолическое артериальное давление."),
    FeatureRequirement(name="blood_pressure_diastolic", title_ru="Диастолическое АД", type="number", required=False, source_priority=["csv", "manual", "pdf"], description="Диастолическое артериальное давление."),
    FeatureRequirement(name="glucose", title_ru="Глюкоза", type="number", required=False, source_priority=["csv", "manual", "pdf"], description="Уровень глюкозы."),
    FeatureRequirement(name="cholesterol", title_ru="Холестерин", type="number", required=False, source_priority=["csv", "manual", "pdf"], description="Уровень холестерина."),
    FeatureRequirement(name="hearing_loss", title_ru="Снижение слуха", type="boolean", required=False, source_priority=["pdf", "manual", "csv"], description="Признак снижения слуха по заключениям специалистов."),
    FeatureRequirement(name="vision_status", title_ru="Зрение", type="string", required=False, source_priority=["pdf", "manual", "csv"], description="Краткое описание статуса зрения."),
    FeatureRequirement(name="neurologist_conclusion", title_ru="Заключение невролога", type="string", required=False, source_priority=["pdf", "manual", "csv"], description="Текст заключения невролога."),
    FeatureRequirement(name="psychiatrist_conclusion", title_ru="Заключение психиатра", type="string", required=False, source_priority=["pdf", "manual", "csv"], description="Текст заключения психиатра."),
    FeatureRequirement(name="narcologist_conclusion", title_ru="Заключение нарколога", type="string", required=False, source_priority=["pdf", "manual", "csv"], description="Текст заключения нарколога."),
    FeatureRequirement(name="lab_abnormalities", title_ru="Отклонения лаборатории", type="list", required=False, source_priority=["csv", "pdf", "manual"], description="Список значимых лабораторных отклонений."),
    FeatureRequirement(name="diagnosis_codes", title_ru="Коды диагнозов", type="list", required=False, source_priority=["csv", "pdf", "manual"], description="Коды МКБ или локальные коды диагнозов."),
]


REQUIREMENTS_BY_NAME = {item.name: item for item in FEATURE_REQUIREMENTS}
