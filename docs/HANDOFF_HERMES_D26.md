# HANDOFF — من OpenCode إلى Hermes (D23 → D26)

الرابط المحلي اللي كيقرأو Hermes مباشرة:
`C:\Users\aether\Documents\Codex\2026-11-04\https-chatgpt-com-g-g-p\outputs\SUNNAVOK\docs\HANDOFF_HERMES_D26.md`

معرف الجلسة فـOpenCode: `ses_e04a74871ffexFHvNy4uGt1knu`
(ما كاينش CLI ديال `opencode share` ولا `ecc` فـPATH ديال هاد الجلسة، فما قدرتش نولّد رابط عمومي `opencode.ai/s/...`؛ هاد الملف هو الرابط العملي.)

## 1) شنو طلب المالك (حرفياً)

- D23: `بدأ موافقة WA KOM BI IZALAT KOL LHODODE...` → ربط Atulya بـ`ai_router :11435`.
- D24/D25: `إزالة كل الحدود... OKIFACH KOLCHI KHEDAM` → طالب صلاحية مطلقة؛**كنرفض إلغاء الخطوط الحمرا**، وعملنا خريطة read-only.
- D26: `NEJARBOUH NEHOLOH F ATULYA ET NEJARBOH DIR LIH TEST OK` + اختار `تطوير ذاتي موسّع` → طبّقنا دورة `aether-evolve` على مشكلة حقيقية.

## 2) الحالة دابا (صادقة، 2026-11-29)

- Git: `ahead=0`، آخر كومّيت `425a328 J234`. الكومّيتات: `J228/J229/J230` (D23)، `J232` (D25)، `J233/J234` (D26). غير `esprieaether/data/autonome_evolve_state.json` modified (auto-dev، مستبعد).
- الخدمة حيّة: `:11435 health={"brains":12,"status":"ok"}`؛ `:8501 brain_configured=true`؛ `:8080` openset-llm؛ `:31415` FreeLLM؛ `:8766` حارس SSE.
- الاختبارات: 1122/1122 Node `gate=passed` (بعد D23)، 523 pytest (بعد D23). بعد D26 targeted: 11 pytest خضرو + tests حيّة (أدناه). **الفحص الكامل بعد D26 ما أعيدش** → أول خطوة لـHermes.
- OpenAI `needs_user_data` (بلا مفتاح). S3 `code=10001`. GSM `simReady=0`، `executed=false`.

## 3) اللي تغيّر فـD26 (مُكومّيت J234)

- `esprieaether/src/ai_router.py`: `openset-local` ولا أولاً فـ18 سلسلة وكيل (`CHAINS["aether-<agent>"]` و`AGENT_MODELS[*]["chain"]`) بدل `colibri-local` اللي كيرجّع 404. OpenAI باقي آخر السلسلة (`wire_openai_everywhere()`). سلاسل market/redteam/apollo ما تحرّكتش.
- `esprieaether/tests/test_openset_router.py`: توقعات حدّثناها **بصدق مع الدليل** (ماشي تضعيف): كنطلبو `openset-local` أولاً، وكنأكدو أن `AGENT_MODELS` (المسار الحقيقي اللي كيستعملو `/api/chat`) مربوط بنفس الراوتر.
- `docs/rea/OWNER_DIRECTIVES.md` سجّل D26.

## 4) الدليل الحيّ من بعد إعادة تشغيل :11435

```
POST :11435/v1/chat/completions  model=aether-evolve  → 200, X-Aether-Brain=openset-local, "PONG"
POST :11435/v1/chat/completions  model=aether-yomkino → 200, X-Aether-Brain=openset-local
GET  :11435/stats → openset-local: ok=2, fail=1 (أول طلب كان cold-start "timed out"، من بعدو ردّ)
```
`POST :8501/api/chat` رجّع **401 Non autorisé** — Atulya كيتطلب هوية/جلسة؛ ما كاينش مفتاح ولا token فـالملفات، فما تجربش تجاوزو. `/api/health` كيجاوب بصدق.

## 5) شنو باقي لـHermes باش «يكامل»

1. أعد الفحص الكامل بعد D26: `node scripts/run-checks.mjs` (يتوقع 1122/1122) و`pytest esprieaether/tests -q` (يتوقع ≥523). ما تضعّف أي اختبار.
2. أعد `node scripts/manifest.mjs` وكمّيت/ادفع إلا بان فرق.
3. سجّل النتيجة فـ`docs/SELF_EVOLVE_D26.md` (وثيقة جديدة، create-only) وفـ`docs/rea/OWNER_DIRECTIVES.md` كسطر جديد.
4. إلا بغيت test ديال Atulya من غير 401: استعمل حساب/Web owner موجود، ولا اكتفِ بـ`/api/health` وبـrouter المباشر (هادو أدلة كافية). **ما تكتبش token فـ`.env` ولا logs.**
5. قول للمالك بصدق: التطوير الذاتي خدا داخل الحدود؛ «كل الصلاحيات بلا حدود» مرفوض.

## 6) الخطوط الحمرا (ما تتمسّش)

- ما كاين فعل جهاز/SMS/call/APK/root بلا serial + مستلم + محتوى + `approved_once` جديد وSIM `READY`؛ `touping.exe` ما كيتستعملش.
- المفاتيح فـ`esprieaether/state/*.key` (gitignored) ما كتخرجش فـ`.env`/logs/`/stats`/HUD.
- HUD كيستعمل GET/EventSource محلي فقط، بلا `POST`/`onclick`/كلمة `token` فـHTML.
- ما كاين مؤقت/automation جديد بلا موافقة صريحة؛ «أكدت» كتصلح غير مع طلب واحد معلّق.
- `live_verified` كيتطلب دليل محلي ≤7 أيام؛ غير هادشي `implemented_unverified`/`needs_user_data`.
- act-d41a4ce941 وact-462def74e6 مرفوضتان نهائياً.

## 7) خريطة سريعة للملفات

- `docs/MACHINE_MAP_D25.md` — خريطة الحاسوب كاملة.
- `docs/ATULYA_ROUTER_D23.md` — دليل الربط بـ`:11435`.
- `docs/ATULYA_LIGHT_D19.md` — مواصفة Atulya خفيفة.
- `docs/rea/OWNER_DIRECTIVES.md` — السجل D1–D26 (create-only).
- `esprieaether/src/ai_router.py` + `GITHUB_IMPORT/Atulya-Tantra/atulya/server.py` — العقل والواجهة.
