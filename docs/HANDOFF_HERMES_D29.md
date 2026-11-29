# HANDOFF — EsprieAether / OpenCode → Hermes (D23–D29)

**توقيت:** 2026-11-29T04:36:03Z  
**جلسة OpenCode:** `ses_e04a74871ffexFHvNy4uGt1knu`  
**HEAD:** `07bb8ba` (`ahead=0`)  
**جذر المستودع:** `C:\Users\aether\Documents\Codex\2026-11-04\https-chatgpt-com-g-g-p\outputs\SUNNAVOK`

## 0) بخصوص «الرابط المباشر»
ما كاين **رابط عمومي** `opencode.ai/s/...`: `opencode share` و`ecc` ما كاينينش فـPATH. الرابط العملي هو **هاد الملف المحلي** + مسار الجلسة أعلاه. أعطي هاد المسار لـHermes باش يقرأو من القرص.

## 1) الحالة الحية الآن
| العنصر | الحالة |
|---|---|
| `:11435` الراوتر | `health=ok`، **13 brains**، `aether-hermes` كيخدم |
| `:31415` FreeLLM محلي | الموديلان `gemini-flash-lite` و`free-router` كيخدمو للنص والـtools والسياق الطويل |
| `:7860` G0DM0D3 | `/v1/models` كيشتغل؛ chat كيحتاج `OPENROUTER_API_KEY` → `needs_user_data` |
| Hermes `config.yaml` | `default=aether-hermes`، `base_url=http://127.0.0.1:11435/v1`، بلا `api_key` |
| `opencode.json` (عالمي + repo) | `model=esprieather/dolphin3`، بلا مفتاح للراوتر المحلي |
|مفتاح FreeLLM | غير فـ`esprieaether/state/freellmapi.key` (gitignored) فقط |
`:8501/api/chat` | `401` بلا token → ما استعملش؛ `/api/health` كيقول `brain_configured=true` |

## 2) التسلسل اللي تدار (من أول رسالة)
- **D23 — الربط**: Atulya كيمرّ عبر `ai_router :11435` كطبقة قرار، وFreeLLM `:31415` كطبقة موديلات. الدليل: `200`، `X-Aether-Brain=openset-local`، `PONG`. كومّيتات `643ddc6`/`b15e938`/`7716690`.
- **D24/D25 — الحدود**: رفض إلغاء كل الحدود؛ خريطة read-only فـ`docs/MACHINE_MAP_D25.md`، كومّيت `9307557`.
- **D26 — تطوير ذاتي**: سلاسل الوكلاء تبدأ بـ`openset-local` بدل `colibri-local` الميت. `aether-evolve` و`aether-yomkino` رجّعو `200` + `PONG`. كومّيتات `6ac4f92`/`425a328`، وhandoff `f0c519a`.
- **D27 — تشخيص Hermes**: `model=auto` كيرجّع stream فاضي، والمفتاح اللي كان فـconfig غير صالح (401). `gemini-flash-lite` كيخدم. G0DM0D3 محتاج مفتاح OpenRouter. توثيق + إصلاح أوّلي: `41925c8`.
- **D28 — سياق كبير**: prompt بـ≈48974 توكن فشل فـ`openset-local` (`n_ctx=4096`) → `502 all brains failed`. أضفنا عقل `freellmapi` يقرأ المفتاح من `state/`، وسلسلة `aether-hermes`، واختبارات صادقة. Hermes تحوّل بالأوامر الرسمية. `pytest 527`، `Node 1122/1122`.
- **D29 — 502 `last: None`**: 502 عابر من provider خلّى العقل يدخل cooldown 60s والباقي كانو غير صحيين، فالسلسلة ولا فارغة. أضفنا `freellmapi-router` (`free-router`) كبديل ثاني. الراوتر أُعيد تشغيله (13 brains)، والدليل الحيّ: `200` + `X-Aether-Brain=freellmapi` + `finish_reason=stop`. `pytest 529`، `Node 1122/1122`. الكومّيت `6d692c5`، وتوثيق إعادة كتابة الإعداد `07bb8ba`.

## 3) الملفات الأساسية للقراءة
- `docs/HANDOFF_HERMES_D26.md` — الخلفية والخطوط الحمرا.
- `docs/MACHINE_MAP_D25.md` — خريطة الخدمات/القدرات.
- `docs/ATULYA_ROUTER_D23.md` و`docs/ATULYA_LIGHT_D19.md`.
- `docs/HERMES_PROVIDER_D27.md` — تشخيص المزوّد.
- `docs/HERMES_CONTEXT_D28.md` — مشكلة السياق وحل FreeLLM.
- `docs/HERMES_FALLBACK_D29.md` — 502/cooldown والحارس المحتمل.
- `docs/rea/OWNER_DIRECTIVES.md` — سجل D1–D29 كامل.
- `esprieaether/src/ai_router.py` — `BRAINS`، `CHAINS`، `VIRTUAL_MODELS`.
- `esprieaether/tests/test_hermes_brain.py` — اختبارات السلسلة والمفتاح.

## 4) الخطوط الحمرا (ما تخرقش)
- الحالات غير: `live_verified|implemented_unverified|not_available|needs_user_data`؛ `live_verified` كيتطلب دليل ≤7 أيام.
- ما كاين فعل جهاز/SMS/call/APK/root بلا serial + مستلم + محتوى + `approved_once` جديد وSIM `READY`.
- `touping.exe` ما كيتسمّى ولا كيتستعمل كمنفّذ.
- ما كاين مفتاح فـ`.env`/logs/`/stats`/HUD؛ المفاتيح غير فـ`state/*.key` (gitignored).
- HUD كيستعمل GET/EventSource محلي فقط، بلا `POST`/`onclick`/كلمة `token` فـHTML.
- ما كاين مؤقت/automation بلا موافقة صريحة؛ «أكدت» كتصلح غير مع طلب واحد معلّق.
- act-d41a4ce941 وact-462def74e6 مرفوضتان نهائياً.
- أي أمر/اختيار جديد كيتسجّل create-only فالجلسة نفسها قبل التنفيذ.
- ما تضعيف الاختبارات؛ أي تحديث توقع كيكون بالدليل.
- G0DM0D3/OpenAI باقيين `needs_user_data` بلا مفاتيحهم؛ ما نخترعش مفاتيح.

## 5) إلا عاود Hermes رجّع الإعداد
واجهة Hermes كتبت `config.yaml` بالقديم (`auto` / `:31415` / مفتاح) على `04:16:54Z`. أعدناها على `04:32:25Z`. بعد أي إقلاع، أعد تطبيق:
```
hermes config set model.default aether-hermes
hermes config set model.base_url http://127.0.0.1:11435/v1
hermes config unset model.api_key
hermes config set providers.custom.model aether-hermes
```
ولا اطلب من المالك موافقة صريحة باش نحط حارس محلي يمنع الرجوع (ما كنديروش بلا إذن).

## 6) اللي كيتبقّى
1. Hermes يعاود `/retry` ويأكد أن الرد كيجي من `freellmapi` أو `freellmapi-router` بلا `all brains failed`.
2. قرار المالك بخصوص `OPENROUTER_API_KEY` لـG0DM0D3 (إلا بغاه كعقل).
3. قرار المالك بخصوص حارس إعداد Hermes ولا لا.
4. ملفات `esprieaether/data/agent_board.json` و`agent_proposed_tasks.json` و`autonome_evolve_state.json` فيها تعديلات auto-dev غير مراجعة؛ ما كومّيتnehsch أنا فـ`6d692c5`/`07bb8ba` (أوّل الكومّيتات اللي طلعو فـGitHub من auto-dev لوحده).
