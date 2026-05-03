import requests
import time
from docx import Document

BASE_URL = "https://api.hh.ru/vacancies"

queries = {
    "Junior": "Django Junior",
    "Middle": "Django Middle",
    "Senior": "Django Senior"
}


def get_vacancies(query, limit=100):
    result = []
    page = 0

    while len(result) < limit:
        params = {
            "text": query,
            "per_page": 20,
            "page": page
        }

        r = requests.get(BASE_URL, params=params, timeout=10)
        data = r.json()

        items = data.get("items", [])
        if not items:
            break

        for item in items:
            result.append({
                "id": item["id"],
                "title": item["name"],
                "url": item["alternate_url"]
            })

            if len(result) >= limit:
                break

        print(f"{query}: страница {page+1} → {len(result)} вакансий")
        page += 1
        time.sleep(0.2)

    return result[:limit]


def get_details(vacancy_id):
    try:
        r = requests.get(f"https://api.hh.ru/vacancies/{vacancy_id}", timeout=10)
        data = r.json()

        salary = data.get("salary")
        if salary:
            salary_text = f"{salary.get('from')} - {salary.get('to')}"
        else:
            salary_text = "не указано"

        desc = data.get("description", "")[:150].replace("\n", " ")

        return salary_text, desc
    except:
        return "", ""


def main():
    doc = Document()
    doc.add_heading("Django вакансии (AUTO DOCX)", 0)

    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"

    headers = ["Уровень", "Название", "URL", "Зарплата", "Описание"]
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h

    total = 0

    for level, query in queries.items():
        print(f"\nСбор: {level}")

        vacancies = get_vacancies(query, 100)

        for v in vacancies:
            salary, desc = get_details(v["id"])

            row = table.add_row().cells
            row[0].text = level
            row[1].text = v["title"]
            row[2].text = v["url"]
            row[3].text = salary
            row[4].text = desc

            total += 1
            time.sleep(0.1)

    doc.save("vacancies.docx")

    print(f"\nГотово 🚀 DOCX создан. Всего: {total} вакансий")


if __name__ == "__main__":
    main()