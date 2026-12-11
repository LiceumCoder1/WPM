#!/usr/bin/env python3
"""Сверка координат seed.sql с OpenStreetMap (Nominatim). Не часть деплоя."""
import re, json, time, math, urllib.request, urllib.parse

src = open("seed.sql", encoding="utf-8").read()
rows = re.findall(
    r"\((\d+),\s*'([^']+)',\s*\n\s*'(.+?)',\s*\n\s*([\d.]+),\s*([\d.]+),\s*'([^']+)'\)",
    src, re.S)
assert len(rows) == 50, f"Ожидалось 50 строк, найдено {len(rows)}"

QUERIES = {
    1: "парк Зарядье, Москва", 2: "ЦПКиО Парк Горького, Москва",
    3: "парк Сокольники, Москва", 4: "Измайловский парк, Москва",
    5: "Аптекарский огород, Москва", 6: "смотровая площадка Воробьёвы горы, Москва",
    7: "Воронцовский парк, Москва", 8: "Третьяковская галерея, Лаврушинский, Москва",
    9: "Пушкинский музей, Волхонка, Москва", 10: "Исторический музей, Москва",
    11: "Музей космонавтики, Москва", 12: "Бункер 42, 5-й Котельнический, Москва",
    13: "Музей Москвы, Зубовский бульвар", 14: "Дарвиновский музей, Москва",
    15: "Бородинская панорама, Москва", 16: "собор Василия Блаженного, Москва",
    17: "Храм Христа Спасителя, Москва", 18: "Новодевичий монастырь, Москва",
    19: "Крутицкое подворье, Москва", 20: "церковь Троицы в Никитниках, Москва",
    21: "Елоховский собор, Москва", 22: "Донской монастырь, Москва",
    23: "церковь Николая Чудотворца в Хамовниках, Москва",
    24: "памятник Минину и Пожарскому, Москва", 25: "памятник Юрию Долгорукому, Москва",
    26: "Рабочий и колхозница, Москва", 27: "памятник Петру I Церетели, Москва",
    28: "памятник Пушкину, Пушкинская площадь, Москва", 29: "памятник Жукову, Москва",
    30: "памятник Кириллу и Мефодию, Москва", 31: "памятник Гагарину, Москва",
    32: "Могила Неизвестного Солдата, Москва", 33: "усадьба Кусково, Москва",
    34: "усадьба Останкино, Москва", 35: "Царицыно дворец, Москва",
    36: "церковь Вознесения Коломенское, Москва", 37: "усадьба Люблино, Москва",
    38: "Большой театр, Москва", 39: "ГУМ, Москва", 40: "Главное здание МГУ, Москва",
    41: "Дом Пашкова, Москва", 42: "здание МИД, Смоленская, Москва",
    43: "Ленинградский вокзал, Москва", 44: "Северный речной вокзал, Москва",
    45: "Красная площадь, Москва", 46: "Манежная площадь, Москва",
    47: "Пушкинская площадь, Москва", 48: "Театральная площадь, Москва",
    49: "Софийская набережная, Москва", 50: "Патриаршие пруды, Москва",
}

def nominatim(q):
    url = ("https://nominatim.openstreetmap.org/search?" +
           urllib.parse.urlencode({"q": q, "format": "json", "limit": 1}))
    req = urllib.request.Request(url, headers={"User-Agent": "wpm-db-design/1.0 (student guide educational project)"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

out = open("coords_check.tsv", "w", encoding="utf-8")
out.write("id\ttitle\tseed_lat\tseed_lon\tosm_lat\tosm_lon\tdelta_m\tosm_match\n")
flagged = []
for rid, title, desc, lat, lon, cat in rows:
    rid, lat, lon = int(rid), float(lat), float(lon)
    q = QUERIES[rid]
    try:
        res = nominatim(q)
    except Exception as e:
        res = []
        print(f"{rid:2d} ERROR {e}")
    if res:
        olat, olon = float(res[0]["lat"]), float(res[0]["lon"])
        # расстояние в метрах (плоская аппроксимация, достаточно для сверки)
        dm = math.hypot((lat - olat) * 111320,
                        (lon - olon) * 111320 * math.cos(math.radians(lat)))
        match = res[0]["display_name"][:70]
        out.write(f"{rid}\t{title}\t{lat}\t{lon}\t{olat}\t{olon}\t{dm:.0f}\t{match}\n")
        mark = "OK " if dm <= 400 else ">>>"
        if dm > 400:
            flagged.append((rid, title, dm, olat, olon, match))
        print(f"{mark} {rid:2d} {title[:40]:40s} delta={dm:7.0f} m  osm=({olat:.5f},{olon:.5f}) {match[:60]}")
    else:
        out.write(f"{rid}\t{title}\t{lat}\t{lon}\t-\t-\t-\tNOT_FOUND\n")
        flagged.append((rid, title, -1, None, None, "NOT_FOUND"))
        print(f"??? {rid:2d} {title[:40]:40s} NOT FOUND по запросу: {q}")
    time.sleep(1.15)  # rate limit Nominatim: max 1 req/s
out.close()
print("\n=== Требуют внимания (>400 м или не найдено): ===")
for f in flagged:
    print(f)
