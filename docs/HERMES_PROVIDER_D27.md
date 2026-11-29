# D27 — إصلاح مزوّد Hermes: من `auto` المكسور إلى الراوتر المحلي

التوقيت: 2026-11-29T03:43:00Z. الحالة: `live_verified` للدليل المحلي (منافذ + ردود حيّة)؛ `needs_user_data` لـG0DM0D3.

## 1) شنو كان كيحصل

Hermes رجّع: `provider=custom, model=auto` → `empty stream with no finish_reason` بعد 3 محاولات.

التشخيص (قراءة فقط، بلا طباعة أي مفتاح):

| الفحص | النتيجة |
|---|---|
| `config.yaml` → `model.default` / `providers.custom.model` | `auto` |
| `config.yaml` → `api_key` | مفتاح **غير صالح**: `:31415` رجّع `401 Invalid API key` |
| `:31415/v1/chat/completions` بـ`model=auto` (بالمفتاح الصحيح) | انتهى بلا status / stream فاضي |
| `:31415/v1/chat/completions` بـ`gemini-flash-lite` | `200` + `PONG`، وstream كينتهي بـ`finish_reason: stop` و`[DONE]` |
| `:31415` بـ`free-router` | `200` + `PONG` |
| `:31415` بـ`gemini-2.5-flash-lite` | `404` (الcatalog قديم؛ الموديل موقوف عند Google) |
| `:7860/v1/chat/completions` (G0DM0D3) | `400 missing_api_key`: `OPENROUTER_API_KEY` غير مضبوط فالسيرفر |
| `:11435` بـ`aether-auto` و`aether-local` | `200`، `X-Aether-Brain=openset-local`، `PONG` (stream كيشتغل) |

## 2) اللي تدار

`C:\Users\aether\AppData\Local\hermes\config.yaml` (نسخة احتياطية قبل التعديل: `config.yaml.bak-d27-20261129T034259Z`):

- `model.default`: `auto` → **`aether-auto`**
- `model.base_url` و`providers.custom.base_url`: `:31415` → **`:11435/v1`**
- `providers.custom.model`: `auto` → **`aether-auto`**، وزدنا `aether-local` فقائمة الموديلات
- `fallback_providers`: `custom/auto` → **`custom/aether-local`** (لا يزال `nous` كما هو)
- `api_key`: المفتاح غير الصالح **تُفرّغ** (`""`) — ما كاين أي مفتاح فـHermes من بعد، والصحيح باقي غير فـ`esprieaether/state/freellmapi.key` (gitignored).

## 3) لماذا ماشي G0DM0D3 / FreeLLM مباشرة

- **G0DM0D3**: كيحتاج `OPENROUTER_API_KEY` فالسيرفر ولا فالطلب؛ ما كاينش → `needs_user_data`. ما كنخترعش مفتاح ولا نرسل طلب بلا إذن.
- **FreeLLM مباشرة**: المفتاح اللي كان فـHermes غير صالح (401). المفتاح الصحيح موجود، لكن إدخالو فـ`config.yaml` كيخرق قاعدة «المفتاح غير فـ`state/freellmapi.key`». الحل المحلي اللي ما كيخرقش القاعدة هو الراوتر `:11435` اللي كيخدم بلا مفتاح وكيمرّ عبر `openset-local`.
- إلا بغيت FreeLLM كمزوّد مباشر، خياران (بموافقة صريحة منك): إمّا نكتب المفتاح فـ`config.yaml` المحلي (gitignored)، وإمّا نبني bridge صغير يقرأ المفتاح من `state/` ويحقنه من جهة السيرفر بلا ما يظهر فأي إعداد.

## 4) مهم قبل ما كيتفعّل

Hermes كيقرأ الإعداد عند الإقلاع. **أعد تشغيل Hermes من عندك** (أو `/retry` من بعد إعادة التشغيل) باش ياخد الإعداد الجديد. ما أعدتش أنا من عندي باش ما نقطعش جلستك.

بعد إعادة التشغيل، الجواب المتوقع: `model=aether-auto`، `provider=custom`، بلا أخطاء SSE، والرد ييجي من `:11435`.

## 5) الحدود

ما كاين مفتاح فـHermes ولا فـ`.env` ولا logs، ولا فعل جهاز، ولا مؤقت، ولا تعديل اختبارات، ولا اتصال خارجي جديد.
