# src/rules.py
from __future__ import annotations

from dataclasses import dataclass
import re
# 1) Ключевые слова по категориям
KEYWORDS: dict[str, list[str]] = {
    "groceries": [
        "силпо", "сiльпо", "silpo", "атб", "novus", "ашан", "auchan", "eko", "eko-market", "metro",
        "fora", "фора", "furshet", "kiosk",
        "хлеб", "хліб", "молоко", "кефир", "йогурт", "сыр", "сир",
        "овощ", "овоч", "овощи", "овочі", "фрукты", "фрукти", "яблок", "яблук",
        "арбуз", "кавун", "вода", "печенье", "печив", "чай", "кава", "кофе", "яйц",
    ],
    "clothes": [
        "zara", "h&m", "hm", "bershka", "pull&bear", "stradivarius", "reserved", "ostin",
        "waikiki", "lcw", "colins", "uniqlo", "sinsay",
        "футболк", "джинс", "куртк", "штаны", "брюки", "свитшот", "свитер", "пальто",
        "одежд", "одяг", "кроссовк", "кеды", "взутт", "обув", "носк", "шкарпет",
    ],
}

# 2) На категорию собираем ОДИН регэкс (альтернации), регистронезависимый
#    Важно: без границ слова, т.к. слова даны как фрагменты (например, "футболк").
def _make_category_regex(words: list[str]) -> re.Pattern:
    # Убираем дубли и экранируем, собираем в одно выражение
    unique = sorted(set(words))
    alternation = "|".join(re.escape(w) for w in unique)
    # Флаг (?i) = IGNORECASE, чтобы не тащить re.I отдельно
    return re.compile(rf"(?i)(?:{alternation})")

_CAT_TO_RX: dict[str, re.Pattern] = {
    cat: _make_category_regex(words) for cat, words in KEYWORDS.items()
}

def _count_hits(text: str, rx: re.Pattern) -> int:
    # Количество всех попаданий в тексте
    return len(rx.findall(text))

def classify_by_rules(merchant: str | None, note: str | None) -> tuple[str, float]:
    """
    Возвращает (label, score) по ключевым словам.
    Правила:
      - считаем все совпадения внутри категории;
      - берём категорию с максимумом совпадений;
      - если совпадений нет — other, 0.0
      - 1 попадание -> 0.6, 2+ попаданий -> 1.0
    """
    # casefold() лучше чем lower() для юникода
    text = f"{merchant or ''} {note or ''}".casefold()

    hits_by_cat = {cat: _count_hits(text, rx) for cat, rx in _CAT_TO_RX.items()}
    best_cat, best_hits = max(hits_by_cat.items(), key=lambda kv: kv[1])

    if best_hits == 0:
        return "other", 0.0

    score = 1.0 if best_hits >= 2 else 0.6
    return best_cat, score


# ---------- интерфейс для CLI ----------

@dataclass(frozen=True)
class Pred:
    label: str
    score: float

def classify_row(merchant: str | None, note: str | None) -> Pred:
    label, score = classify_by_rules(merchant, note)
    return Pred(label=label, score=float(score))
