import argparse
import csv
import sys
from pathlib import Path
from tabulate import tabulate
import os


def read_csv_files(file_paths):
    """Чтение данных из CSV файлов"""
    all_data = []

    for file_path in file_paths:
        # Проверяем несколько возможных мест
        possible_paths = [
            file_path,  # Как есть
            Path(file_path),  # Абсолютный/относительный путь
            Path("data_csv") / file_path,  # В папке data_csv
            Path("data_csv") / (file_path + ".csv"),  # С расширением
            Path() / "data_csv" / file_path,  # Текущая директория/data_csv
        ]

        actual_path = None
        for path in possible_paths:
            if isinstance(path, str):
                path_obj = Path(path)
            else:
                path_obj = path

            if path_obj.exists():
                actual_path = path_obj
                break

        if not actual_path:
            print(f"Ошибка: файл '{file_path}' не найден")
            print("Искал в:")
            for path in possible_paths:
                print(f"  - {path}")
            sys.exit(1)

        print(f"Чтение файла: {actual_path}")

        try:
            with open(actual_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                if not reader.fieldnames:
                    print(f"Ошибка: файл '{actual_path}' пуст")
                    sys.exit(1)

                required_columns = {'country', 'gdp'}
                if not required_columns.issubset(set(reader.fieldnames)):
                    print(f"Ошибка: файл '{actual_path}' должен содержать колонки: country, gdp")
                    sys.exit(1)

                rows = list(reader)
                if not rows:
                    print(f"Предупреждение: файл '{actual_path}' не содержит данных")
                else:
                    all_data.extend(rows)
                    print(f"  Прочитано {len(rows)} записей")

        except UnicodeDecodeError:
            print(f"Ошибка: файл '{actual_path}' имеет некорректную кодировку")
            sys.exit(1)
        except csv.Error as e:
            print(f"Ошибка чтения CSV файла '{actual_path}': {e}")
            sys.exit(1)

    return all_data


def calculate_average_gdp(data):
    """Расчет среднего ВВП по странам"""
    country_stats = {}

    for row in data:
        country = row['country'].strip()
        gdp_str = row['gdp'].strip()

        try:
            gdp = float(gdp_str)
        except ValueError:
            print(f"Предупреждение: некорректное значение ВВП '{gdp_str}' для страны '{country}' - пропускаем")
            continue

        if country not in country_stats:
            country_stats[country] = {'total': 0.0, 'count': 0}

        country_stats[country]['total'] += gdp
        country_stats[country]['count'] += 1

    # Рассчитываем средние значения
    averages = []
    for country, stats in country_stats.items():
        if stats['count'] > 0:
            avg_gdp = stats['total'] / stats['count']
            averages.append((country, avg_gdp))

    # Сортируем по убыванию ВВП
    averages.sort(key=lambda x: x[1], reverse=True)

    return averages


def generate_report(data, report_type):
    """Генерация отчета"""
    if report_type == 'average-gdp':
        result = calculate_average_gdp(data)

        if not result:
            print("Нет данных для формирования отчета")
            return ""

        # Формируем таблицу
        table_data = []
        for i, (country, avg_gdp) in enumerate(result, 1):
            table_data.append([i, country, f"{avg_gdp:,.2f}"])

        headers = ["№", "Страна", "Средний ВВП"]
        table = tabulate(table_data, headers=headers, tablefmt="simple")

        return table

    else:
        print(f"Ошибка: неизвестный тип отчета '{report_type}'")
        print("Доступные отчеты: average-gdp")
        sys.exit(1)


def main():
    """Основная функция"""
    parser = argparse.ArgumentParser(
        description='Анализ макроэкономических данных',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--files',
        nargs='+',
        required=True,
        help='Пути к CSV файлам (например: data1.csv data2.csv или economic1.csv)'
    )

    parser.add_argument(
        '--report',
        type=str,
        required=True,
        help='Тип отчета (пока только average-gdp)'
    )

    # Парсим аргументы
    args = parser.parse_args()

    # Показываем текущую рабочую директорию
    print(f"Текущая директория: {os.getcwd()}")
    print(f"Ищу файлы: {args.files}")

    # Читаем данные
    print(f"Чтение {len(args.files)} файлов...")
    data = read_csv_files(args.files)

    if not data:
        print("Ошибка: не удалось загрузить данные из файлов")
        sys.exit(1)

    print(f"Загружено {len(data)} записей из всех файлов")

    # Генерируем отчет
    print(f"Формирование отчета '{args.report}'...")
    report_table = generate_report(data, args.report)

    # Выводим отчет
    if report_table:
        print("\n" + "=" * 50)
        print(f"ОТЧЕТ: {args.report}")
        print("=" * 50)
        print(report_table)
        print(f"\nОтчет успешно сформирован для {len(data)} записей!")


if __name__ == "__main__":
    main()