# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup

RSS_URL = "https://www.vedomosti.ru/rss/articles.xml"
OUTPUT_FILE = "news.html"
NEWS_COUNT = 5


def get_news(count=NEWS_COUNT):
    response = requests.get(
        RSS_URL,
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "xml")

    news = []
    for item in soup.find_all("item")[:count]:
        title = item.title.get_text(strip=True) if item.title else "Без заголовка"
        link = item.link.get_text(strip=True) if item.link else "#"
        date = item.pubDate.get_text(strip=True) if item.pubDate else ""

        raw = item.description.get_text() if item.description else ""
        description = BeautifulSoup(raw, "html.parser").get_text(" ", strip=True)

        news.append(
            {"title": title, "link": link, "date": date, "description": description}
        )

    return news


def make_html(news):
    rows = []
    for n in news:
        rows.append(
            "    <dt>\n"
            f"      <a href='{n['link']}'>{n['title']}</a>\n"
            f"      ({n['date']})\n"
            "    </dt>\n"
            f"        <dd>{n['description']}</dd>"
        )

    return (
        "<!DOCTYPE html>\n"
        "<html lang='ru'>\n"
        "<head>\n"
        "  <meta charset='utf-8'>\n"
        "  <title>Последние новости</title>\n"
        "</head>\n"
        "<body>\n"
        "<h1>Последние новости</h1>\n"
        "<dl>\n"
        + "\n".join(rows)
        + "\n</dl>\n"
        "</body>\n"
        "</html>\n"
    )


def main():
    news = get_news()

    if not news:
        print("Новости не найдены — возможно, изменился формат ленты.")
        return

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(make_html(news))

    print(f"Готово: {len(news)} новостей сохранено в {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
