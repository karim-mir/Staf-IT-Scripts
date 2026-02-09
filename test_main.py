import pytest
import tempfile
import os
from pathlib import Path
from main import read_csv_files, calculate_average_gdp, generate_report


def create_test_csv(content, filename="test.csv"):
    """Создает временный CSV файл для тестирования"""
    temp_dir = tempfile.mkdtemp()
    filepath = os.path.join(temp_dir, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return filepath


def test_read_csv_files_valid():
    """Тест чтения корректного CSV файла"""
    csv_content = """country,year,gdp,gdp_growth
United States,2023,25462,2.1
China,2023,17963,5.2"""

    filepath = create_test_csv(csv_content)
    data = read_csv_files([filepath])

    assert len(data) == 2
    assert data[0]['country'] == 'United States'
    assert data[0]['gdp'] == '25462'
    assert data[1]['country'] == 'China'

    # Убираем временный файл
    os.remove(filepath)
    os.rmdir(os.path.dirname(filepath))


def test_read_csv_files_missing_columns():
    """Тест чтения CSV с отсутствующими колонками"""
    csv_content = """country,year,gdp_growth
United States,2023,2.1"""

    filepath = create_test_csv(csv_content)

    # Должен завершиться с ошибкой
    with pytest.raises(SystemExit):
        read_csv_files([filepath])

    os.remove(filepath)
    os.rmdir(os.path.dirname(filepath))


def test_calculate_average_gdp():
    """Тест расчета среднего ВВП"""
    test_data = [
        {'country': 'USA', 'gdp': '100'},
        {'country': 'USA', 'gdp': '200'},
        {'country': 'China', 'gdp': '150'},
        {'country': 'China', 'gdp': '250'},
    ]

    result = calculate_average_gdp(test_data)

    # Проверяем количество стран
    assert len(result) == 2

    # Проверяем правильность расчета
    countries = [country for country, _ in result]
    values = [value for _, value in result]

    assert 'USA' in countries
    assert 'China' in countries
    assert 150.0 in values  # Среднее для USA (100+200)/2
    assert 200.0 in values  # Среднее для China (150+250)/2


def test_calculate_average_gdp_sorting():
    """Тест сортировки по убыванию ВВП"""
    test_data = [
        {'country': 'A', 'gdp': '100'},
        {'country': 'A', 'gdp': '200'},  # Среднее 150
        {'country': 'B', 'gdp': '300'},
        {'country': 'B', 'gdp': '400'},  # Среднее 350
    ]

    result = calculate_average_gdp(test_data)

    # Страна B должна быть первой (больший ВВП)
    assert result[0][0] == 'B'
    assert result[0][1] == 350.0
    assert result[1][0] == 'A'
    assert result[1][1] == 150.0


def test_calculate_average_gdp_invalid_values():
    """Тест обработки некорректных значений ВВП"""
    test_data = [
        {'country': 'USA', 'gdp': '100'},
        {'country': 'USA', 'gdp': 'invalid'},  # Некорректное значение
        {'country': 'USA', 'gdp': '200'},
    ]

    # Не должно вызывать ошибку, только предупреждение
    result = calculate_average_gdp(test_data)

    assert len(result) == 1
    assert result[0][0] == 'USA'
    # Должно быть среднее из 100 и 200 = 150
    assert result[0][1] == 150.0


def test_generate_report_average_gdp():
    """Тест генерации отчета average-gdp"""
    test_data = [
        {'country': 'USA', 'gdp': '100'},
        {'country': 'USA', 'gdp': '200'},
    ]

    report = generate_report(test_data, 'average-gdp')

    # Проверяем, что отчет содержит нужную информацию
    assert "USA" in report
    assert "150" in report  # Форматированное значение


def test_generate_report_invalid_type():
    """Тест генерации отчета с неверным типом"""
    test_data = [{'country': 'USA', 'gdp': '100'}]

    # Должен завершиться с ошибкой
    with pytest.raises(SystemExit):
        generate_report(test_data, 'invalid-report')


# Тесты для интеграции
def test_full_pipeline():
    """Тест полного пайплайна"""
    csv_content = """country,year,gdp
USA,2023,100
USA,2022,200
China,2023,300
China,2022,400"""

    filepath = create_test_csv(csv_content)

    # Чтение
    data = read_csv_files([filepath])
    assert len(data) == 4

    # Расчет
    averages = calculate_average_gdp(data)
    assert len(averages) == 2

    # Сортировка (China должна быть первой)
    assert averages[0][0] == 'China'
    assert averages[0][1] == 350.0

    # Генерация отчета
    report = generate_report(data, 'average-gdp')
    assert "China" in report
    assert "USA" in report

    os.remove(filepath)
    os.rmdir(os.path.dirname(filepath))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])