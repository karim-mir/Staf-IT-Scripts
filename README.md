# Анализ макроэкономических данных
Скрипт для обработки CSV-файлов с макроэкономическими показателями стран. Формирует отчеты на основе переданных данных.

## Старт
```commandline
poetry shell
```
```
python main.py --files economic1.csv economic2.csv --report average-gdp
```

## Запуск тестов

```commandline
pytest test_main.py -v
```

## Проверка покрытия тестами
```commandline
pytest --cov=main --cov-report=term-missing
```

## Для ревьюера
Тесты покрывают 66% кода, включая обработку ошибок и краевые случаи. Основная логика в `main.py`, тесты в `test_main.py`.