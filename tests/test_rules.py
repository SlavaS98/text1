from src.rules import classify_by_rules

def _pred(m, n):
    return classify_by_rules(m, n)[0]

def test_groceries_basic():
    assert _pred("Silpo", "арбуз и хлеб") == "groceries"
    assert _pred("АТБ", "овочі і хліб") == "groceries"

def test_clothes_basic():
    assert _pred("Zara", "футболка") == "clothes"
    assert _pred("LC Waikiki", "носки") == "clothes"

def test_other_when_no_hits():
    assert _pred("Comfy", "кабель и мышь") == "other"
