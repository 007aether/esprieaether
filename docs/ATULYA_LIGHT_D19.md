# D19 — Atulya واجهة خفيفة، EsprieAether هو العقل الأساسي

الحالة: `implemented_unverified` (مواصفة/قرار مبني على قراءة محلية للملفات، ماشي تجربة حيّة جديدة).
التوقيت: 2026-11-29T03:05:00Z.

## طلب المالك (حرفي)

`DABA BRIT IWALI HOWA 3KAL TANAWI DYAL ATULYA FHAMTI LFIKRA BACH TWALI ATULYA KHEFIFA O ESPRRIEAETHER AKEWA ET KETARAH HADO 3LA AGENT TATAWIR ET CHOUACH RAYKOL LINA ODAKHAL GA3 LI AGENT ET L3KOLA I 3ANDNA BACH NLKAW AFDAL HAL`

## المعنى (تأويل، ماشي دليل)

Atulya كيولي واجهة/قشرة خفيفة، وEsprieAether (router :11435 + orchestrator :11436 + agent_mesh :11437) كيبقى العقل والقرار. وكيل التطوير (`aether-evolve`، ومعه `aether-yomkino`) كيدير التحليل، وكل الوكلاء/المحركات المحلية كيعطيو رأيهم، باش نختار أحسن حل بلا فعل خارجي.

## الخريطة اللي قرأناها (قراءة فقط)

### أين Atulya دابا
- الجسر المحلي: `esprieaether/scripts/serve_g0dm0d3.mjs` — HUD `:3860`، API `:7860`، Dashboard `:5100`، Atulya `:8501`، FreeLLM `:31415`، Voice `:5105`؛ proxy `/atulya/*` و`/api/*` كيصلّح CSP وregister-origin.
- الإقلاع: `START_ATULYA_TANTRA.cmd` و`esprieaether/scripts/keep_alive.ps1` و`start_esprieaether_247.ps1`.
- النواة المستوردة: `GITHUB_IMPORT/Atulya-Tantra/atulya/{server.py,settings.py,persona.py}` و`tools/plugins/brain/{engine.py,providers.py}`.
- الواجهة: `esprieaether/G0DM0D3/out/jarvis.html` (بطاقة أتوليا داخل الحارس، رابط `http://localhost:3860/` من D17).

### تصحيح بعد الفحص الحي (D22) — ما كاين تناقض فالإعداد
- `START_ATULYA_TANTRA.cmd:18-23` كيضبط `ATULYA_MODEL_BASE_URL=http://127.0.0.1:8080/v1` و`ATULYA_MODEL_NAME=openset-llm`؛ والفحص الحي كيأكد `:8080/health=ok` و`/v1/models=openset-llm`.
- `:8501/api/health` كيرجّع `brain_configured=true` (وvoice/speech/vision جاهزين). الدليل فـ`esprieaether/state/openset_llm_install.json` وJ204 كيقول إن التثبيت تحقق بـSHA و`CHAT=PONG`.
- الاختبارات `esprieaether/tests/test_atulya_local_brain_launcher.py:16-17` و`tests/jarvis_atulya.test.mjs:95` كتفرض `:8080` و`openset-llm` و`ATULYA_FREELLM_PRIMARY='1'`. تبديل الموديل لـ`:11435` كيكسّر خدمة شغّالة وكيطلب تضعيف اختبارات → **مرفوض**.
- اللي كان متأكل غير التعليق فالسطر 46 والوثيقة القديمة J79 (كيقولو `:31416`)؛ التعليق تصحّح، وما مسّنا أي إعداد.
→ Atulya واجهة خفيفة على `openset-llm` المحلي، و`:11435` طبقة قرار/توجيه فوقها.

### أين العقل الأساسي
- `src/ai_router.py`: `:54-130` الأدمغة، `:132-149` سلاسل النماذج، `:153-196` وكلاء `aether-*`, `:274-294` التوجيه، `:390-449` `/v1/chat/completions`، `:459-492` `/decide`، المنفذ `:11435`.
- `src/orchestrator.py`: `:53-89` 7 وكلاء، `:152-185` يستدعي الـrouter، `:206-209` `/agents`، المنفذ `:11436`.
- `src/agent_mesh.py`: `:78-102` `evolve`/`yomkino`، `:254-276` دورة الوكلاء، المنفذ `:11437`.
- `esprieaether/src/local_brain.py`: `:277-344` `/health`، `/v1/models`، `/v1/chat/completions`؛ العمّال `:31501` dolphin3، `:31502` hermes3، `:31503` llama32uncensored.

### وكيل التطوير المطلوب
- ما كاينش اسم `TATWIR` فالكود. الأقرب: **`aether-evolve`** (تطوير ذاتي)، و**`aether-yomkino`** (توجيه وتطوير شامل)، والمحركان `src/evolve_agent.py` و`src/autonome_evolve.py`.
- قرار سابق (D13): `gemini-flash-lite` عبر FreeLLMAPI للسرعة، و`esprieather/dolphin3` محلياً لـOpenCode.

## القرار/المواصفة (ماشي تنفيذ)

1. Atulya كيبقى `:8501` كواجهة+Darija+صوت/أدوات، والموديل ديالو `openset-llm` على `:8080` (حالة حيّة). `ai_router :11435` و`orchestrator :11436` كيديرو قرار/توجيه الوكلاء فالSTACK؛ ربط `chat` ديال Atulya بالـrouter مباشرة كيبقى اقتراح **غير مطبّق**.
2. المدخل الوحيد للموديلات/الاستهلاك هو `freellm` المحلي (D14) و`freellm-thinking` (D17/D18)؛ ما كاين مفتاح فالواجهة ولا `POST` جديد.
3. وكيل التطوير المعيّن: `aether-evolve` للتنفيذ الذاتي، `aether-yomkino` للتوجيه، بمشاركة `research-monitor`، `guardian`، `planner`، `vault`، `rea`، `self-heal`. الرأي كيتسجّل كـ`decision/spec` فالسجل.
4. خطوة D21 (توحيد على `:11435`) **توقّفت** فـD22: `:8080` شغّال والاختبارات كتفرضو، فما تبدّل أي إعداد. اللي تدار غير تصحيح التعليق فـ`START_ATULYA_TANTRA.cmd:46`. أي تغيير للـmodel endpoint كيتطلب موافقة صريحة جديدة ومراجعة الاختبارات بلا تضعيف.
5. حدود باقية: لا فعل جهاز، لا تثبيت حزم، لا مؤقت، لا مفتاح فـ`.env`/logs/`/stats`؛ `live_verified` كيتطلب دليل حديث ≤7 أيام.

## ملاحظات Vault المرتبطة

`[[99_ESPRIEAETHER_LINKS_D20]]` · `[[99_FREELLM_D14]]` · `[[99_D17_G0DM0D3]]` · `[[atulya]]` · `[[ROOT__ESPRIEATHER_ATULYA_J79]]`
