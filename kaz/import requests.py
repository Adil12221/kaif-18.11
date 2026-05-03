import requests
import time
from docx import Document

BASE_URL = "https://api.hh.ru/vacancies"

queries = {
    "Junior": "Django Junior",
    "Middle": "Django Middle",
    "Senior": "Django Senior"
}

results = []


def get_vacancies(query):
    vacancies = []

    for page in range(5):
        try:
            params = {
                "text": query,
                "per_page": 20,
                "page": page
            }

            response = requests.get(BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):
                vacancies.append({
                    "id": item["id"],
                    "title": item["name"],
                    "url": item["alternate_url"]
                })

            print(f"  Страница {page + 1}: {len(data.get('items', []))} вакансий")
            time.sleep(0.3)

        except Exception as e:
            print(f"Ошибка страницы {page + 1}: {e}")

    return vacancies


def get_details(vacancy_id):
    try:
        url = f"https://api.hh.ru/vacancies/{vacancy_id}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        salary = data.get("salary")

        if salary:
            salary_text = f"{salary.get('from')} - {salary.get('to')}"
        else:
            salary_text = "Not specified"

        description = data.get("description", "")
        description = description[:200].replace("\n", " ")

        return salary_text, description

    except Exception as e:
        print(f"Ошибка details {vacancy_id}: {e}")
        return "", ""


# ===== MAIN =====

for level, query in queries.items():
    print(f"Собираю: {level}")

    vacancies = get_vacancies(query)

    for vac in vacancies:
        salary, description = get_details(vac["id"])

        results.append({
            "level": level,
            "title": vac["title"],
            "url": vac["url"],
            "salary": salary,
            "description": description
        })

        time.sleep(0.2)


# ===== DOCX =====

doc = Document()
doc.add_heading('Вакансии Django разработчиков', 0)

table = doc.add_table(rows=1, cols=5)
table.style = 'Table Grid'

headers = ['Уровень', 'Название', 'URL', 'Зарплата', 'Описание']

for i, h in enumerate(headers):
    table.rows[0].cells[i].text = h

for r in results:
    row = table.add_row().cells
    row[0].text = r["level"]
    row[1].text = r["title"]
    row[2].text = r["url"]
    row[3].text = r["salary"]
    row[4].text = r["description"]

doc.save("vacancies.docx")

print(f"Готово 🚀 собрано: {len(results)} вакансий")