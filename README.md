# Medical AI Assistant for Occupational Health Screening

> Hackathon project for detecting possible occupational health contraindications using medical examination data, text features and classical machine learning.

This project was developed during the **MMC x VK Data Hack**.
The goal was to build an AI assistant that helps an occupational health physician quickly analyze medical examination records, identify possible contraindications and highlight risk factors that require additional attention.

The system does **not replace a doctor** and does not make a final medical decision.
It works as a decision-support tool: it speeds up primary analysis, structures medical data and provides explainable hints for expert review.

**Core stack:** Python · CatBoost · TF-IDF · Scikit-learn · FastAPI · TypeScript

---

## Русская версия

# AI-ассистент врача-профпатолога для выявления противопоказаний к профдеятельности

## Краткое описание

Проект подготовлен в рамках хакатона MMC x VK Data Hack. Его цель — помочь врачу-профпатологу быстрее выявлять возможные противопоказания к профессиональной деятельности на основе данных медицинского осмотра.

Система анализирует медицинские заключения, МКБ-коды, группу здоровья, вредные производственные факторы и текстовые медицинские признаки. На выходе она предварительно определяет риск наличия противопоказаний и предлагает вредные факторы, с которыми могут быть связаны ограничения.

Решение не заменяет врача и не принимает финальное медицинское заключение. Оно работает как AI-ассистент: помогает подсветить рисковые случаи, ускорить первичный анализ и дать профпатологу объяснимую подсказку для проверки.

## Бизнес-контекст

Типовой процесс профосмотра выглядит так:

1. Работодатель направляет сотрудника на обязательный медицинский осмотр.
2. Сотрудник проходит профильных врачей и лабораторные исследования.
3. Профпатолог анализирует заключения, диагнозы, группу здоровья и вредные факторы на рабочем месте.
4. По итогам врач принимает решение о годности или наличии противопоказаний.

Сложность в том, что противопоказание зависит не только от диагноза. Один и тот же диагноз может иметь разное значение для разных производственных факторов. Поэтому врачу важно быстро сопоставить медицинские данные с факторами из направления и выделить случаи, где требуется особое внимание.

## Данные

В решении используются следующие основные поля:

- `exam_row_id` — идентификатор строки;
- `medical_exam_id` — идентификатор профосмотра;
- `patient_id` — идентификатор пациента;
- `consultation_date` — дата заключения;
- `profpathologist_conclusion` — заключение профпатолога;
- `health_group` — группа здоровья;
- `mkb_code` — код МКБ;
- `mkb_description` — описание МКБ;
- `assigned_harmful_factors` — вредные факторы из направления;
- `specialist_conclusions` — заключения профильных врачей;
- `contraindicated_factors` — факторы с противопоказаниями;
- `has_contraindications` — бинарный признак наличия противопоказаний.

## Метрика

Итоговая метрика боевого этапа:

```text
AutonomousScore = 0.7 * F1 + 0.3 * Jaccard
```

Где:

- `F1` оценивает факт наличия противопоказаний: условно “годен / не годен”;
- `Jaccard` оценивает совпадение множества предсказанных факторов с истинными противопоказанными факторами.

Такой формат отражает две части задачи: сначала важно правильно определить сам факт риска, затем — указать конкретные вредные факторы.

## Подход

Финальное решение построено как воспроизводимый classical ML pipeline без внешних языковых моделей.

Ключевые элементы:

- `TF-IDF` по медицинским текстам;
- `CatBoost` по табличным и медицинским признакам;
- ensemble моделей для бинарного определения противопоказаний;
- missing indicators, так как пропуски в медицинских данных оказались информативными;
- append-only medical tokens: медицинские токены добавляются поверх исходного текста, а не заменяют его;
- pairwise factor classifier для выбора конкретных противопоказанных факторов;
- per-factor thresholds для более аккуратного выбора факторов;
- обязательная фильтрация: предсказанные факторы должны входить в `assigned_harmful_factors`.

Важные ограничения по признакам:

- `exam_row_id` не используется как признак;
- `patient_id` не используется как история пациента;
- `medical_exam_id` не используется как прямой предиктивный признак;
- финальные предсказания проходят форматную проверку перед сохранением.

## Что улучшило результат

Развитие решения шло постепенно:

- базовый `TF-IDF + LinearSVC`: около `0.468`;
- `Optuna + CatBoost + ensemble`: около `0.599`;
- missing indicators: около `0.602`;
- append-only medical tokens: около `0.60309`.

Также были проверены гипотезы, которые не дали прироста:

- calibration ухудшила public score;
- агрессивная нормализация медицинского текста ухудшила recall, потому что разрушала полезные исходные формулировки;
- часть rule-based rescue-экспериментов не дала прироста, потому что ensemble уже находил многие из этих случаев;
- слишком агрессивное предсказание факторов увеличивало число лишних positive rows и ухудшало боевой score.

## Результаты

Binary stage:

- лучший public score: `0.60309`;
- финальный файл: `submissions/final/submission_binary_public_best.csv`.

Battle stage:

- лучший public score: `0.55385`;
- финальный файл: `submissions/final/submission_battle_public_best.csv`.

Дополнительный файл для кандидатного factor submission:

- `submissions/final/submission_factors_public_candidate.csv`.

## Структура проекта

```text
src/
  код подготовки признаков, обучения и финального inference

models/
  сохранённые модели и конфигурации threshold

submissions/final/
  финальные файлы отправки

reports/final/
  финальные отчёты и snapshot результатов

archive/
  история экспериментов и промежуточные артефакты

docs/
  проектная документация и материалы для защиты
```

Ключевые файлы:

- `src/predict_binary_final.py`;
- `src/predict_factors_final.py`;
- `src/predict_battle_final.py`;
- `models/public_best_ensemble/`;
- `models/factor_thresholds.json`;
- `submissions/final/submission_binary_public_best.csv`;
- `submissions/final/submission_factors_public_candidate.csv`;
- `submissions/final/submission_battle_public_best.csv`.

## Запуск

Финальный binary pipeline:

```bash
python -m src.predict_binary_final
```

Создаёт:

```text
submissions/final/submission_binary_public_best.csv
```

Финальный factor candidate pipeline:

```bash
python -m src.predict_factors_final
```

Создаёт:

```text
submissions/final/submission_factors_public_candidate.csv
```

Финальный battle pipeline:

```bash
python -m src.predict_battle_final
```

Создаёт:

```text
submissions/final/submission_battle_public_best.csv
```

## Проверки качества

Перед сохранением финальных файлов проверяется:

- количество строк;
- порядок `exam_row_id`;
- отсутствие `NaN`;
- корректные названия колонок;
- корректный формат факторов;
- отсутствие пробелов после `;`;
- если факторов нет — значение `0`;
- все `factors` входят в `assigned_harmful_factors`.

Для battle submission используется формат:

```text
exam_row_id,factors
```

Если противопоказанных факторов нет, в колонке `factors` записывается `0`. Если факторы есть, они перечисляются через `;` без пробелов.

## MLOps-контур

В финальный проект добавлен лёгкий MLOps-слой вокруг существующих моделей и predict-скриптов.

Он включает:

- model registry: `models/model_registry.json`;
- model card: `reports/final/model_card.md`;
- input validation: проверка структуры входных данных и доли пропусков;
- submission validation: проверка формата binary и battle submissions;
- prediction logging: append-only журнал запусков `logs/prediction_runs.csv`;
- unified runner:

```bash
python -m src.run_pipeline --mode binary
python -m src.run_pipeline --mode battle
```

Runner не дублирует ML-логику и не переобучает модели. Он вызывает существующие финальные predict-команды, выполняет проверки и сохраняет отчёты:

- `reports/final/data_validation_report.md`;
- `reports/final/submission_validation_report.md`.

## Ограничения

- Модель не заменяет врача и не является финальным медицинским решением.
- Качество зависит от полноты и структуры медицинских данных.
- Сложные и пограничные случаи требуют экспертной проверки профпатолога.
- Для промышленного внедрения нужны полноценный веб-интерфейс, логирование, мониторинг качества и механизм обратной связи врача.

## Возможное развитие

Дальнейшее развитие решения:

- веб-интерфейс для врача;
- загрузка CSV, PDF и архивов медицинских документов;
- OCR и более надёжный парсинг PDF;
- объяснение причин решения модели;
- подтверждение, исправление или отклонение результата врачом;
- накопление обратной связи;
- дообучение на подтверждённых случаях;
- интеграция с медицинской информационной системой.
