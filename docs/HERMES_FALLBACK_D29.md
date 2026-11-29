# D29 — 502 `all brains failed. last: None`: cooldown, pas une panne totale

التوقيت: 2026-11-29T04:25:00Z. الحالة: `live_verified` للتشخيص، و`implemented_unverified` للإصلاح حتى إعادة تشغيل الراوتر.

## 1) رسالة Hermes

```
⚠️ Model fallback: aether-hermes via custom could not respond
(HTTP 502: all brains failed. last: None); using aether-local via custom.
```

## 2) التشخيص الحيّ (قراءة فقط)

`/stats` ديال `:11435` كيبيّن:

| العقل | الحالة | آخر خطأ |
|---|---|---|
| `freellmapi` | كان في cooldown | `HTTP 502` من `:31415`: «All 1 routed attempt(s) failed with upstream provider errors» |
| `openset-local` | غير صحي | `400 exceeds context size (12414 tokens > 4096)` |
| `llm7-fast` | غير صحي | `400 Model does not support vision input` |
| `ollama-local` | غير صحي | `WinError 10061` (اتصال مرفوض) |
| `openai` | `requires_key=True` بلا مفتاح | كيتجاهَز |

`last: None` معناه **ما كاين ولا عقل قابل للاستعمال فاللحظة ديال الطلب**: كانو كاملين فـcooldown بعد فشل سريع، و`openai` ماعندوش مفتاح. يعني الـ502 من الراوتر نتيجة cooldown، ماشي أن الراوتر م شغّال.

## 3) فحص شكل الطلب (بلا طباعة أي مفتاح)

|:31415 + موديل|نص قصير|نص طويل ~43k| tools|طويل + tools|صورة (vision)|
|---|---|---|---|---|---|
|`gemini-flash-lite`|200 + finish|200 + finish|200 + finish|200 + finish|400 (ال provider كيرفض vision)|
|`free-router`|200 + finish|200 + finish|200 + finish|200 + finish|400 (نفس الحد)|

النص والـtools ماشي هو اللي كيفشل؛ اللي بان هو **502 عابر من provider**، والـcooldown ديال 60 ثانية كيخلي إعادة المحاولة ديال Hermes (33s) تلقى السلسلة فارغة.

## 4) الإصلاح

- عقل جديد `freellmapi-router` على نفس البوابة `:31415` بموديل `free-router`، kitقرأ المفتاح من `state/freellmapi.key` (نفس الملف gitignored، بلا `.env` ولا logs).
- سلسلة `aether-hermes` ولات: `freellmapi → freellmapi-router → openset-local → llm7-fast → ollama-local → openai` (الـ`openai` كيزيدو `wire_openai_everywhere()` تلقائياً).
- حتى إلا شريك أول في cooldown، الثاني كيخدم؛ ما كنقلّلش الـcooldown باش ما نضربش الـprovider.
- ما تبدّل أي اختبار بالضعف: زدنا اختبار صريح على ترتيب السلسلة وعلى المفتاح المشترك.

## 5) اللي كيتبقّى

1. إعادة تشغيل الراوتر (`ai_router.py` تغيّر) — كيتدار منّا بعد الفحص.
2. إعادة المحاولة من Hermes؛ المتوقع: `X-Aether-Brain` إمّا `freellmapi` وأمّا `freellmapi-router`، بلا `all brains failed`.
3. إلا بعات Hermes صورة/ vision فالطلب، كيجي `400` من الـprovider؛ هادشي حد معروف وماشي قابل للإصلاح بلا موديل يدعم vision. قولّي إلا بغيت نضيف عقل vision محلي.

## 6) ملاحظة مهمة: واجهة Hermes كتعيد كتابة الإعداد

بعد ما ضبطنا `config.yaml` بالأوامر الرسمية (`aether-hermes`، `:11435/v1`، بلا `api_key`)، لقيناه رجع لـ`auto` + `:31415/v1` + المفتاح القديم على `04:16:54Z`. يعني أي تفاعل مع واجهة Hermes ولا إعادة إقلاع كيرجّع الإعداد القديم. أعدنا تطبيق الأوامر على `04:32:25Z` وتحقّقنا من `config get model`.

الحلول المتاحة (بلا فعل تلقائي منّي):
1. أعد تطبيق الأوامر ديالك بعد كل إقلاع ديال Hermes:
   `hermes config set model.default aether-hermes`، `hermes config set model.base_url http://127.0.0.1:11435/v1`، `hermes config unset model.api_key`، `hermes config set providers.custom.model aether-hermes`.
2. ولا تعطيني موافقة صريحة باش نحط حارس محلي صغير (بلا مؤقت مخفي) كيمنع الرجوع للإعداد القديم.

## 7) الحدود

ما كاين مفتاح فـHermes configs ولا logs ولا `/stats`، ولا فعل جهاز، ولا مؤقت، ولا تعديل اختبار بالضعف.
