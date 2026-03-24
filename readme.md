Генератор отчетов о подготовке студентов к экзаменам.
ТЗ: https://docs.google.com/document/d/1QXUVJdRs-xqKD1Z7LeQ0MwOnjiQ_hdmCZg47z0JPRqk/edit?tab=t.0.

В проекте реализована слоистая архитектура с разделением на роли:
    ConsoleManager — интерфейс ввода/вывода,
    FileManager — работа с внешними данными,
    ReportGenerator — генератор отчетов,
    Student — модель данных.
Покрытие тестами (pytest-cov) - 92%.