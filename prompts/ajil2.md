# Ажил 2 — Prompt ба AI-ийн хариулт
AI: ChatGPT (GPT-6.2), 2026-12-18.

## Prompt 1 — зөвхөн код
Дараах Python хэрэгжүүлэлтээс ажиглагдах зан төлөвийг pytest characterization тестээр батал. Бизнес шаардлагыг таамаглахгүй.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True

def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

AI-ийн гаралт: `tests_ai_code_only/test_validators_code_only.py` (12 кейс). Үүнд `a@b`, `@b.com`, `a@@b.com`-ыг одоогийн кодын дагуу True гэж хүлээсэн. Энэ нь спецификаци биш, кодын зан төлөвийн зураглал юм.

## Prompt 2 — бүтэн starter модуль
Дараах файлыг бүхэлд нь өгч байна. Docstring бол бизнесийн спецификаци. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич. Эерэг, сөрөг, зааг утгыг багтааж, тодорхойгүй тайлбаруудыг тусгаарла. pytest тестийг `tests_ai/test_validators.py` хэлбэрээр гарга.

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

## AI-ийн гаралт
`tests_ai/test_validators.py` дахь 21 параметрчилсэн кейс нь AI-ийн анхны санал, өөрчлөөгүй.
- Email: @-ийн тоо, локал хэсэг, домэйн цэг, хоригтой домэйн, хэвийн хаяг.
- Password: 7/8/9 урт, үсэг/тоо/тэмдэгтийн хослол.
- Тодруулах асуулт: домэйны үсгийн том жижиг ялгаа болон `a@.com`-ийн зөвшөөрөл тодорхойгүй. Том жижиг үсгээр хоригийг тойруулахгүй, харин цэгийн тухай бичсэн дөрвөн нөхцөлийг шууд мөрдөх гэсэн тайлбар санал болгосон.

## Шийдвэрийн дараах засвар
`validators.py`-д email-ийн гурван дутуу нөхцөл (яг нэг @, домэйнд цэг, локал хоосон биш) болон test.com-ийн case-insensitive хориг нэмнэ. Password-ийн хэрэгжүүлэлт зөв тул өөрчлөхгүй. Тестийн хүлээлт солихгүй.
