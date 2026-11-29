# D28 — Hermes كيخدم بسياق كبير عبر FreeLLM فالراوتر

التوقيت: 2026-11-29T04:05:00Z. الحالة: `live_verified` (دليل محلي حيّ).

## 1) المشكلة اللي بانّت من بعد D27

Hermes ولا كيختار `aether-auto`، ولكن بعت prompt كبير (≈48974 توكن) فـ`openset-local` اللي عندو `n_ctx=4096`، فرجّع:

```
HTTP 400: request (48974 tokens) exceeds the available context size (4096 tokens)
```

والسلسلة بقات حتى `502 all brains failed. last: None`، والـfallback `aether-local` رجّع `502 last: ollama-heavy`.

يعني المشكلة ما كانتش غير المفتاح: **الحجم ديال السياق** مابقاش كيدخل فالعقل المحلي القصير.

## 2) الدليل اللي خدنا القرار عليه

| الفحص | النتيجة |
|---|---|
| `:31415` + `gemini-flash-lite` + stream + 43502 توكن | `200`، `finish_reason=stop`، `[DONE]` |
| `:11435` + `aether-hermes` + stream + ~43k توكن | `200`، `X-Aether-Brain=freellmapi`، `finish_reason=stop`، `[DONE]`، الرد `PONG` |
| `:11435/stats` | ما كاينش أي مفتاح فالإحصاء |

## 3) اللي تغيّر

### الراوتر (`esprieaether/src/ai_router.py`)
- عقل `freellmapi` ولا كيشير للبوابة المحلية `:31415/v1` بموديل `gemini-flash-lite` (بدل `https://freellmapi.com` + `free-auto` اللي كيرجّع stream فاضي).
- المفتاح كيتقرأ غير من `esprieaether/state/freellmapi.key` (gitignored) عبر `_read_freellm_key()`؛ ما كيتكتبش فـ`.env` ولا logs ولا `/stats`.
- سلسلة جديدة `aether-hermes`: `freellmapi → openset-local → llm7-fast → ollama-local → openai`، ومسجّلة فـ`VIRTUAL_MODELS`.

### Hermes
- استعملنا أمر Hermes الرسمي (ماشي تحرير يدوي، لأن التطبيق كيعيد كتابة قسم `model`):

```
hermes config set model.default aether-hermes
hermes config set model.base_url http://127.0.0.1:11435/v1
hermes config unset model.api_key
hermes config set providers.custom.model aether-hermes
```

- النتيجة من `hermes fallback list`: `Primary: aether-hermes (via custom)`، والـfallback: `upstage/solar-mini4:free (nous)` و`aether-local (custom)`.
- ما كاين أي `api_key` فـ`model` ديال Hermes من بعد `unset`.

## 4) لماذا هاد الحل

- كيخلي المفتاح فـمكان واحد فقط (`state/freellmapi.key`)، بلا ما يظهر فإعداد Hermes.
- كيستعمل FreeLLM اللي عندنا فعلاً، وموديل متاح ومُتحقق منه (`gemini-flash-lite`).
- كيحتفظ بـ`openset-local` كبديل محلي للأسئلة القصيرة، وبـOpenAI آخر السلسلة (بلا مفتاح → معطّل).
- `G0DM0D3` باقي `needs_user_data`: كيحتاج `OPENROUTER_API_KEY` فالسيرفر، ما كاينش.

## 5) التحقق الكامل (صدق بالأرقام)

- `pytest esprieaether/tests -q`: **527 passed**، بلا فشل (بعد ما ولّى مفتاح FreeLLM كيتقرأ غير من `state/freellmapi.key`، ماشي من `.env`).
- أول تشغيل لـ`node scripts/run-checks.mjs` رجّع `pass 1095 / fail 27`. السببين كانو **خارج كود D28**:
  1. 25 اختبار installer قراو `manifest.json` قديم بسبب تزامن التشغيل مع إعادة توليد الـmanifest؛ الـhash الصحيح كان مكتوب من بعد.
  2. اختبار `opencode_uncensored.test.mjs` لقى `~/.config/opencode/opencode.json` بـ`model=freellmapi/auto` (تغيّر على 04:01:01)، غير `esprieather/dolphin3` اللي كيطلبو الاختبار.
- اللي تدار: أعدنا توليد `manifest.json`، ورجّعنا `opencode.json` من نسخته اللي كانت قبل التغيير (مع نسخة احتياطية جديدة `.bak-d28-20261129T041136Z`)، بلا ما نبدّل أي اختبار. اختبارات `install.test.mjs` و`opencode_uncensored.test.mjs` رجعو **35/35**.

## 6) اللي كيتبقّى على المالك

أعد تشغيل Hermes (أو أعد إرسال الطلب) باش ياخد الإعداد الجديد. الراوتر شغّال بـ`aether-hermes` ومُختبَر حيّاً بالسياق الكبير، فالجواب المتوقع كيجي من `freellmapi` بلا أخطاء SSE.

## 7) الحدود

ما كاين فعل جهاز، ولا مؤقت، ولا تعديل اختبارات بالضعف، ولا مفتاح فـ`.env`/logs/الواجهة.
