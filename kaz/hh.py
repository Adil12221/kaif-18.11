import requests
import time
import re
from docx import Document

BASE_URL = "https://api.hh.ru/vacancies"

# --- Расширенные словари ---
LEVEL_QUERIES = {
    "Junior": [
        "django junior",
        "django intern",
        "django trainee",
        "django стажер",
        "django без опыта",
    ],
    "Middle": [
        "django middle",
        "django developer",
    ],
    "Senior": [
        "django senior",
        "django lead",
        "django python senior",
    ],
}

# fallback если совсем пусто
FALLBACK = "django developer"

# ключевые слова для фильтра по описанию
LEVEL_KEYWORDS = {
    "Junior": ["junior", "intern", "trainee", "стаж", "без опыта"],
    "Middle": ["middle", "опыт", "2 года", "3 года"],
    "Senior": ["senior", "lead", "старший", "5 лет", "6 лет"],
}


# --- Получение вакансий ---
def fetch_page(query, page):
    params = {
        "text": query,
        "per_page": 20,
        "page": page,
    }
    r = requests.get(BASE_URL, params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def collect_vacancies(queries, limit=100):
    collected = []
    seen_ids = set()
    page = 0

    for q in queries:
        page = 0

        while len(collected) < limit:
            data = fetch_page(q, page)
            items = data.get("items", [])

            if not items:
                break

            for it in items:
                if it["id"] in seen_ids:
                    continue

                seen_ids.add(it["id"])

                collected.append({
                    "id": it["id"],
                    "title": it["name"],
                    "url": it["alternate_url"]
                })

                if len(collected) >= limit:
                    break

            print(f"[{q}] page {page+1} → {len(collected)}")
            page += 1
            time.sleep(0.2)

        if len(collected) >= limit:
            break

    return collected


# --- Детали вакансии ---
def get_details(vacancy_id):
    try:
        r = requests.get(f"{BASE_URL}/{vacancy_id}", timeout=10)
        data = r.json()

        salary = data.get("salary")
        if salary:
            salary_text = f"{salary.get('from')} - {salary.get('to')}"
        else:
            salary_text = "не указано"

        desc = data.get("description", "")
        clean_desc = re.sub("<.*?>", "", desc).lower()

        return salary_text, clean_desc[:200]

    except:
        return "", ""


# --- Фильтр уровня ---
def match_level(description, level):
    keywords = LEVEL_KEYWORDS[level]
    return any(k in description for k in keywords)


# --- Основной процесс ---
def main():
    doc = Document()
    doc.add_heading("HH Django вакансии (умный сбор)", 0)

    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"

    headers = ["Уровень", "Название", "URL", "Зарплата", "Описание"]
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h

    stats = {"Junior": 0, "Middle": 0, "Senior": 0, "salary": 0}

    for level, queries in LEVEL_QUERIES.items():
        print(f"\n🚀 Сбор уровня: {level}")

        vacancies = collect_vacancies(queries, 100)

        # fallback если пусто
        if not vacancies:
            print("⚠️ fallback → расширяем запрос")
            vacancies = collect_vacancies([FALLBACK], 100)

        for v in vacancies:
            salary, desc = get_details(v["id"])

            # фильтрация
            if not match_level(desc, level):
                continue

            row = table.add_row().cells
            row[0].text = level
            row[1].text = v["title"]
            row[2].text = v["url"]
            row[3].text = salary
            row[4].text = desc

            stats[level] += 1
            if salary != "не указано":
                stats["salary"] += 1

            time.sleep(0.1)

    doc.save("vacancies.docx")

    print("\n📊 Аналитика:")
    print(f"Junior: {stats['Junior']}")
    print(f"Middle: {stats['Middle']}")
    print(f"Senior: {stats['Senior']}")
    print(f"С зарплатой: {stats['salary']}")
    print("\nГотово 🚀 файл vacancies.docx")


if __name__ == "__main__":
    main()