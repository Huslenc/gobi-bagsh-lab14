# Ажил 3 — Self-healing
AI: ChatGPT (GPT-6.2), 2026-12-18.

## Prompt
Хуучин Playwright тестийн `#loginBtn` локатор demo-v2.html дээр TimeoutError өглөө. Дараах DOM-ыг үзээд шинэ локатор санал болго, итгэлцлийн үндэслэл, эрсдэл болон семантик хувилбарыг тайлбарла. Өөр товчийг санамсаргүй дарахгүй байхаар шалгах тест санал болго.

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

## AI-ийн хариулт
- Өгөгдсөн DOM-д `#loginBtn` алга. Шинэ товч нь `form.auth-form` доторх `type="submit"` атрибуттай ганц button.
- Self-healing санал: `page.locator('form.auth-form button[type="submit"]')`. Энэ DOM-д итгэлцэл өндөр: формын зориулалт, submit төрөл, "Нэвтрэх" текст гурав тохирч байна. Хоёр submit товч нэмэгдэх, формын class солигдох үед найдвартай биш.
- Дарахаас өмнө `toHaveCount(1)`, `toHaveText('Нэвтрэх')` шалгах нь буруу target сонгогдох эрсдэлийг бууруулна.
- Семантик хувилбар: `page.getByRole('button', { name: 'Нэвтрэх', exact: true })`. Энэ нь v1/v2 дээр ижил хэрэглэгчид харагдах үүрэг, нэрийг ашиглана.
- Хэрэгжсэн тестүүд: `tests_pw/login.spec.ts`.
- AI-ийн санал нь бодит автомат self-healing plugin биш; DOM өөрчлөгдсөний дараа AI-аар нэг удаа шинэ locator санал болгуулж шалгасан туршилт.
