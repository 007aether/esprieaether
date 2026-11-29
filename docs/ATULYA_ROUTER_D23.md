# D23 — Atulya كيمرّ عبر عقل EsprieAether (:11435)

الحالة: `live_verified` (دليل حيّ محلي، 2026-11-29؛ صالح حتى 2026-12-06).

## اللي تغيّر

1. `esprieaether/src/ai_router.py`:
   - عقل جديد `openset-local` على `http://127.0.0.1:8080/v1/chat/completions`، موديل `openset-llm`، بلا مفتاح.
   - ولا أول عقل فسلسلتي `aether-auto` و`aether-local`؛ OpenAI باقي آخر واحد، وترتيب الوكلاء ما تحرّكش.
2. `GITHUB_IMPORT/Atulya-Tantra/atulya/server.py`:
   - مع `ATULYA_AETHER_ROUTER=1` كيجي مزوّد `Aether router` أولاً (`aether-auto` على `:11435/v1`)، من بعدو FreeLLMAPI، والبديل المحلي `dolphin3` على `:31416` باقي.
   - المزوّد الجديد بلا مفتاح، بلا أدوات (`send_tools=False`)، وما كيقرأ أي سرّ من القرص.
   - إلا الراية غير مفعّلة، السلوك القديم باقي كيف ما هو (FreeLLM أولاً).
3. `esprieaether/scripts/keep_alive.ps1`: الراية والـmodel والـbase URL ولاو فـEnv ديال خدمة Atulya. الإقلاع اليدوي `START_ATULYA_TANTRA.cmd` ما مسّش (كيستخدم `openset-llm` على `:8080`).

## لماذا هاد الترتيب

- فحص `:11435/stats` بان أن `colibri-local` (404)، `cherry-studio` (مغلق)، `ollama-*` (مغلق)، `llm7-*` (429)، `groq` (DNS)، و`minimax` (401) كلها غير متاحة؛ `aether-auto` كان كيرجّع 502.
- `:8080` محرك `openset-llm` حيّ ومُتحقق منو من J204، فولّي أول عقل محلي فالسلسلة بدل ما نعطّل الخدمة أو نضعّف الاختبارات.
- FreeLLMAPI (:31415) باقي طبقة الموديلات عند Atulya، و`:11435` ولا طبقة القرار.

## التحقق الحي

- `GET :11435/health` → `{"brains":12,"status":"ok"}`.
- `POST :11435/v1/chat/completions` بـ`model=aether-auto` و`salam PONG` → `200`، `X-Aether-Brain=openset-local`، والمحتوى `PONG`.
- `GET :8501/api/health` بعد إعادة تشغيل الخدمة → `status=ok`، `brain_configured=true`، voice/speech/vision جاهزين.
- اختبارات: 9 pytest فـ`tests/core/test_aether_router_primary.py` + `test_freellm_primary.py`، 10 pytests فـ`esprieaether/tests/test_openset_router.py` + `test_openai_brain.py`، و13 Node فـ`tests/jarvis_atulya.test.mjs`.

## الحدود اللي باقية

- ما كاين فعل جهاز، SMS/call، تثبيت حزم، ولا مؤقت جديد.
- ما كاين مفتاح فالواجهة ولا السجلات؛ `:8080` و`:11435` loopback فقط.
- OpenAI باقي `needs_user_data` حتى يجي مفتاح صريح.
- الرصيد المتبقّي ديال FreeLLMAPI غير مُعلن؛ كنقرأ غير الاستهلاك والموديلات المتاحة.
