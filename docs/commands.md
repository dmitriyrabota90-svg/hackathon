# Команды проекта

## Финальный MLOps runner

Binary stage:

```bash
python -m src.run_pipeline --mode binary
```

Battle stage:

```bash
python -m src.run_pipeline --mode battle
```

Runner выполняет:

1. загрузку test data;
2. input validation;
3. запуск существующего predict-скрипта;
4. submission validation;
5. запись строки в `logs/prediction_runs.csv`.

## Прямые predict-команды

Binary prediction:

```bash
python -m src.predict_binary_final
```

Factor candidate prediction:

```bash
python -m src.predict_factors_final
```

Battle prediction:

```bash
python -m src.predict_battle_final
```

## Проверка Python-кода

```bash
python -m compileall src
```
