import re
from typing import Tuple

KEYWORDS = {
    "groceries": [
        "силпо","сiльпо","silpo","атб","novus","ашан","auchan","eko","eko-market","metro",
        "fora","фора","furshet","kiosk",
        "хлеб","хліб","молоко","кефир","йогурт","сыр","сир",
        "овощ","овоч","овощи","овочі","фрукты","фрукти","яблок","яблук",
        "арбуз","кавун","вода","печенье","печив","чай","кава","кофе","яйц",
    ],
    "clothes": [
        "zara","h&m","hm","bershka","pull&bear","stradivarius","reserved","ostin",
        "waikiki","lcw","colins","uniqlo","sinsay",
        "футболк","джинс","куртк","штаны","брюки","свитшот","свитер","пальто",
        "одежд","одяг","кроссовк","кеды","взутт","обув","носк","шкарпет",
    ],
}

_cat_to_patterns = {cat: [re.compile(re.escape(w), re.IGNORECASE) for w in words]
                    for cat, words in KEYWORDS.items()}

def _count_hits(text: str, patterns) -> int:
    return sum(1 for p in patterns for _ in p.finditer(text))

def classify_by_rules(merchant: str, note: str) -> Tuple[str, float]:
    """Возвращает (label, score) — простая эвристика по ключевым словам."""
    text = f"{merchant or ''} {note or ''}".lower()
    hits = {cat: _count_hits(text, pats) for cat, pats in _cat_to_patterns.items()}
    best_cat, best_hits = max(hits.items(), key=lambda kv: kv[1])
    if best_hits == 0:
        return "other", 0.0
    score = 1.0 if best_hits >= 2 else 0.6
    return best_cat, score
