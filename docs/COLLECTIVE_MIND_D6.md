# العقل الجماعي — D6 (تنفيذ محلي صادق)

التوقيت: 2026-11-29. الأمر: `D6` فـ`docs/rea/OWNER_DIRECTIVES.md`.

## اللي تبدّل

| الجزء | الملف | اللي ولا كاين |
|---|---|---|
| عقل OpenAI إضافي | `esprieaether/src/ai_router.py` | `BRAINS["openai"]`، المسار `aether-openai`، النموذج الافتراضي `gpt-4o-mini` |
| مفتاح آمن | `esprieaether/state/openai.key` (gitignored) | كيتقرا عند التشغيل؛ ماشي فـ`.env`، وماشي فالـlogs ولا `/stats` |
| بوابة صريحة | نفس الملف | بلا مفتاح → `brain_available("openai")` كيرجّع `False`؛ `/stats` كيعطي `configured` و`status` بلا قيمة المفتاح |
| الحارس SSE | `esprieaether/scripts/local_sentinel.py` | `STATE["mind"]` داخل نفس التدفق `GET /events` و`/health`؛ بلا شبكة خارجية |
| لوحة الحارس | `esprieaether/G0DM0D3/out/jarvis.html` | `sentinelMind`: OpenAI + عدد الوكلاء + الروبوتات + ملاحظات Obsidian، من غير `POST`/`onclick`/مصدر خارجي |
| 7 وكلاء + الروبوتات | `esprieaether/src/collective_mind.py` | قراءة سجلات `orchestrator.py` و`robots_system.py` عبر AST، بلا تشغيل خوادم ولا قاعدة بيانات |
| Obsidian | نفس الوحدة + `~/ObsidianVault/EsprieAether` | عدّ الملاحظات محلياً كمعرفة، بلا قراءة محتوى ولا اتصال |

## الحالة الصادقة دابا

- `OPENAI_API_KEY` ما كاينش فالبيئة، و`state/openai.key` ما كاينش → `needs_user_data`؛ OpenAI **مُعلن ومُهيّأ للربط، ماشي شغّال**.
- إلى حطّ المالك مفتاحاً فالملف Gitignored، الحالة كتولي `implemented_unverified`؛ ما كتوليش `live_verified` من هاد الوحدة، حتى إلا كاين دليل محلي قديم.
- «العقل الجماعي» كيتسمّى هكذا فالواجهة كوصف محلي، ولكن بلا ادّعاء تحقق. التسمية النهائية المشروطة فـD6 باقية مشروطة بدليل حديث.
- ما كاين أي فعل جهاز، SMS/call، APK/root، تجاوز عضوية، مؤقت جديد، ولا تثبيت من repo مجهول.

## الاستعمال

```bash
python esprieaether/src/collective_mind.py           # لقطة JSON للعقل الجماعي
python esprieaether/src/ai_router.py                 # router :11435 مع aether-openai
curl http://127.0.0.1:8766/health                     # mind + tools
curl -N http://127.0.0.1:8766/events                 # SSE 1s، نفس لوحة الحارس
```

## D8/D9 — نشر على كل الوكلاء

`wire_openai_everywhere()` كيضيف `openai` في آخر كل سلسلة فـ`CHAINS` و`AGENT_MODELS`، بلا إزاحة الترتيب الحالي. بلا مفتاح كيبقى معطّل، يعني النشر ما بدّلش السلوك دابا. الحارس كيعرض `openaiWiredIntoAllAgents` وأسماء الوكلاء فـ`title` ديال `sentinelMind`.

## D14/D15 — FreeLLMAPI داخل الحارس

لقطة قراءة فقط من `:31415` (`/v1/usage` + `/v1/models`) ولا فـ`STATE["freellm"]` داخل نفس الـSSE والـ`/health`، وواحد السطر فبطاقة العقل الجماعي. 337 موديل، 94 متاح، 38,512,210 توكن مستهلك فشهر 2026-11؛ السقف/المتبقّي غير مُعلن. التفاصيل والقيود فـ`docs/FREELLM_D14.md`.

## الاختبارات

- `esprieaether/tests/test_collective_mind.py` — 10 اختبارات: لا مفتاح، مفتاح بلا تحقق، عدم تسريب القيمة، انتهاء الدليل، عدّ الوكلاء/الروبوتات، Obsidian، عدم الكتابة، منع الشبكة.
- `esprieaether/tests/test_openai_brain.py` — 6 اختبارات: التسجيل، المسار، منع الاستعمال بلا مفتاح، `/stats` بلا سرّ، `/v1/models`.
- `tests/jarvis_sentinel.test.mjs` — تأكيد أن اللوحة كتقرأ `frame.mind` من نفس الـSSE، بلا `POST`.
