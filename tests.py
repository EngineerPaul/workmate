import sys
from datetime import datetime

import pytest

import main


class TestStudent:
    def test_student_dataclass_fields(self):
        student = main.Student(
            student="Ann",
            date=datetime(2024, 6, 1),
            coffee_spent=250,
            sleep_hours=7.5,
            study_hours=4,
            mood="good",
            exam="математика",
        )
        assert student.student == "Ann"
        assert student.coffee_spent == 250
        assert student.exam == "математика"


class TestConsoleManager:
    def test_console_manager_get_args(self, monkeypatch):
        monkeypatch.setattr(
            sys,
            "argv",
            ["prog", "--files", "math.csv", "physics.csv", "--report", "median-coffee"],
        )
        files, report = main.ConsoleManager.get_args()
        assert files == ["math.csv", "physics.csv"]
        assert report == "median-coffee"

    def test_console_manager_display_report(self, capsys):
        data = [("Ann", 200)]
        headers = ["student", "median_coffee"]
        main.ConsoleManager.display_report(data, headers)
        out = capsys.readouterr().out
        assert "Ann" in out
        assert "median_coffee" in out


class TestFileManager:
    def test_file_manager_read_csv_handles_new_and_existing_student(self, tmp_path):
        csv_path = tmp_path / "students.csv"
        data = [
            "Ann,2024-06-01,100,7.0,3,норм,Математика",
            "Ann,2024-06-02,200,6.5,4,норм,Физика",
            "Bob,2024-06-01,300,8.0,5,легенда,Программирование",
        ]
        csv_path.write_text(
            "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
            + "\n".join(data)
            + "\n",
            encoding="utf-8",
        )

        students = {}
        main.FileManager.read_csv(students, str(csv_path))

        assert set(students.keys()) == {"Ann", "Bob"}
        assert len(students["Ann"]) == 2
        assert len(students["Bob"]) == 1
        assert students["Ann"][0].date == datetime(2024, 6, 1)
        assert students["Bob"][0].coffee_spent == 300


class TestReportGenerator:
    def test_report_generator_get_median(self):
        students = {
            "Ann": [
                main.Student("Ann", datetime(2024, 6, 1), 100, 7.0, 3, "норм", "математика"),
                main.Student("Ann", datetime(2024, 6, 2), 200, 6.5, 4, "норм", "физика"),
            ],
            "Bob": [
                main.Student("Bob", datetime(2024, 6, 1), 300, 8.0, 5, "легенда", "Программирование")
            ],
        }

        report, headers = main.ReportGenerator.get_report(students, "median-coffee")

        assert headers == ["student", "median_coffee"]
        assert report == [("Bob", 300), ("Ann", 150)]

    def test_report_generator_get_report_unknown_type(self, capsys):
        report, headers = main.ReportGenerator.get_report({}, "undefined-report")
        out = capsys.readouterr().out

        assert report == []
        assert headers == ["student", "undefined-report"]
        assert "Указанный отчет не найден в системе" in out


class TestMainFlow:
    def test_main(self, monkeypatch):
        calls = {"read": [], "write": None, "display": None}

        def fake_get_args():
            return ["f1.csv", "f2.csv"], "report"

        def fake_read_csv(students, file_path):
            calls["read"].append(file_path)
            students[file_path] = []

        def fake_get_report(students, report_type):
            return [("Ann", 150.0)], ["student", "median_coffee"]

        def fake_display(report, headers):
            calls["display"] = (report, headers)

        monkeypatch.setattr(main.ConsoleManager, "get_args", fake_get_args)
        monkeypatch.setattr(main.FileManager, "read_csv", fake_read_csv)
        monkeypatch.setattr(main.ReportGenerator, "get_report", fake_get_report)
        monkeypatch.setattr(main.ConsoleManager, "display_report", fake_display)

        main.main()

        assert calls["read"] == ["f1.csv", "f2.csv"]
        assert calls["display"] == ([("Ann", 150.0)], ["student", "median_coffee"])
