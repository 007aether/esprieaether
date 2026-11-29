# D14 — FreeLLMAPI: usage et modèles disponibles

trust: unreviewed — قراءة محلية فقط، بلا موافقة على فعل خارجي.

## ما قرأنا (2026-11-29، `:31415`)

| الحقل | القيمة |
|---|---|
| الشهر | `2026-11` |
| إعادة الضبط | `2026-12-01T00:00:00Z` |
| الطلبات | 2440 |
| التوكن المستهلك | 38,512,210 |
| السقف المُعلن | لا (`requestCap=null`, `tokenCap=null`) |
| الرصيد المتبقّي | **غير معروف** — البوابة ما كتعطيوش |

استهلاك التوكن حسب المنصة: kilo 37,382,520 · nvidia 570,775 · google 434,977 · groq 110,926 · ovh 13,012.

`/v1/models`: **337** موديل في القائمة، **94** متاح (`available=true`)، **243** غير متاح بسبب `no_key` (مفتاح منصوب مزيان). `gemini-flash-lite` متاح، وهذا اللي فهمنا إنه الأسرع فـD13.

## الحدود

- التوكن اللي بان هو **مستهلك**، ماشي رصيد. ما كاين أي رقم «متبقّي» صادق نقولو.
- `no_key` كيعني الموديل موجود فالقائمة لكن البوابة ما عندهاش مفتاح المنصة ديالو؛ ما كنحاولش نتجاوزو.
- المفتاح كيبقى فـ`esprieaether/state/freellmapi.key`؛ ما كيخرجش فـ`/health`، SSE، السجلات، ولا الملفات.

## الدمج المحلي

- `esprieaether/src/freellm_quota.py`: GET فقط على `/v1/usage` و`/v1/models`، تخزين مؤقت 60 ثانية فالذاكرة، ولا كتابة.
- `esprieaether/scripts/local_sentinel.py`: `STATE["freellm"]` فنفس تدفق SSE ديال 1 ثانية وفـ`/health`.
- `esprieaether/G0DM0D3/out/jarvis.html`: سطر `FreeLLM: 94/337 موديل · 2440 طلب` داخل بطاقة العقل الجماعي، بـEventSource بلا `POST`. أرقام التوكن كتبقاو فـ`/health` و`/events` والوثائق؛ الحاجز `jarvis_hud.test.mjs` كيمنع كلمة `token` فـHTML.
- الحالة `live_verified` هنا كتعني «قراءة محلية حديثة»، ماشي تحقق من حساب FreeLLMAPI خارجي.

## D17/D18 — ضمن الحارس وقدرات التفكير

- بطاقة «الحارس · نشاط محلي (SSE 1 ثانية)» كتضيف رابط `http://localhost:3860/` (G0DM0D3، GET بسيط) وسطر `FreeLLM: 94/337 موديل · 2440 طلب`.
- `GET /api/jarvis/capabilities` كيعرض قدرة `freellm-thinking` من ملف محلي `state/freellm_thinking.json` (gitignored، بلا مفتاح):
  - `live_verified` مع قراءة حديثة، و`implemented_unverified` من بعد انتهاء صلاحية الدليل.
  - ما كيضيف لا `POST` ولا صلاحية تنفيذ.

## الاختبارات

`esprieaether/tests/test_freellm_quota.py` (5 اختبارات) + `tests/jarvis_sentinel.test.mjs` (6 اختبارات): منع تسريب المفتاح، منع `POST`، عدّ الموديلات، وعدم ادّعاء سقف وهمي.
