import argparse
import csv
import statistics
from tabulate import tabulate
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Student:
    student: str
    date: datetime
    coffee_spent: int
    sleep_hours: float
    study_hours: int
    mood: str
    exam: str


class ConsoleManager:
    """Менеджер взаимодействия с консолью"""

    @staticmethod
    def get_args() -> tuple[list[str], str]:
        """Чтение CLI и возврат `(files, report_type)`"""
        parser = argparse.ArgumentParser(description='Генератор отчетов по данным студентов')
        parser.add_argument(
            '--files',
            nargs='+',
            required=True,
            type=str,
            help='Список CSV-файлов для чтения'
        )
        parser.add_argument(
            '--report',
            required=True,
            type=str,
            choices=['median-coffee'],
            help='Тип отчета',
        )
        passed_arguments = parser.parse_args()
        return passed_arguments.files, passed_arguments.report

    @staticmethod
    def display_report(data: list[tuple[str, int]], headers: list[str]) -> None:
        """Вывод отчета `data` с заголовками `headers`"""
        print(tabulate(data, headers=headers, tablefmt="grid"))


class FileManager:
    """Менеджер по работе с файлами проекта"""

    @staticmethod
    def read_csv(students: dict[str, list[Student]], file_path: str) -> None:
        """Заполнение `students` из CSV; вывод ошибок файла/данных"""
        try:
            with open(file_path, 'r', encoding='utf-8', newline='') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['student'] not in students:
                        students[row['student']] = []
                    try:
                        students[row['student']].append(Student(
                            student=row['student'],
                            date=datetime.strptime(row['date'], '%Y-%m-%d'),
                            coffee_spent=int(row['coffee_spent']),
                            sleep_hours=float(row['sleep_hours']),
                            study_hours=int(row['study_hours']),
                            mood=row['mood'],
                            exam=row['exam'],
                        ))
                    except (TypeError, ValueError):
                        print('Переданы невалидные данные')
        except FileNotFoundError:
            print(f'Файл {file_path} не найден')

    @staticmethod
    def write_csv(report: list[tuple[str, float]], file_path: str) -> None:
        """Запись отчета в CSV (метод пока не реализован)"""
        raise NotImplementedError("Метод не реализован")


class ReportGenerator:
    """Генератор отчетов"""

    @staticmethod
    def get_report(students: dict[str, list[Student]], report_type: str):
        """Возврат `(report, headers)` по `report_type`"""
        match report_type:
            case 'median-coffee':
                return ReportGenerator.get_median_coffee_spent(students)
            case _:
                print('Указанный отчет не найден в системе')
                return [], ['student', report_type]

    @staticmethod
    def get_median_coffee_spent(
        students: dict[str, list[Student]],
        precision: int | None = None,
    ) -> tuple[list[tuple[str, float]], list[str]]:
        """Формирование отчета по медианому чеку за кофе по студентам.
        Сортировка по убыванию"""

        results = []
        for student, cases in students.items():
            coffee_spents = [case.coffee_spent for case in cases]
            median_value = statistics.median(coffee_spents)
            results.append((student, round(median_value, precision)))

        results.sort(key=lambda x: x[1], reverse=True)
        headers=['student', 'median_coffee']
        return results, headers


def main():
    # Получение аргументов из консоли
    files, report_type = ConsoleManager.get_args()

    # Получение отчета
    students = {}
    for file in files:
        FileManager.read_csv(students, file)
    report, headers = ReportGenerator.get_report(students, report_type)

    # отображение отчета
    ConsoleManager.display_report(report, headers=headers)


if __name__ == "__main__":
    main()
