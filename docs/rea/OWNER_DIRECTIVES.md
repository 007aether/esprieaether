# سجل أوامر المالك — REA والبرنامج الجديد

قاعدة: كل ما كيقولو المالك كيتسجّل هنا أولاً كـ`decision` قبل أي تنفيذ. السجل create-only؛ ما كيمسحش القديم، كيزيد غير سطر جديد بتوقيت. الثقة باقية `unreviewed` حتى يأكدها المالك.

## D1 — أمر العمل بـREA والبرنامج الجديد

- **التوقيت:** 2026-11-29T01:27:36Z
- **كلام المالك حرفياً:** `YAK KALT LIK KHADAM REA ET SAYAB LINA BARNAMAJ JEDID DYALNA NKHADMO BIH 3LACH MAKATABAKCH LI KANKOLIK`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** خدم مع REA؛ والبرنامج الجديد اللي خلّاه لينا هو اللي نخدمو بيه؛ ولمّا كيقول شي حاجة، كتبها فالسجل.
- **التصنيف:** `decision` — أمر المالك، ماشي ملاحظة تقنية.
- **التطبيق الحالي:** البرنامج اللي فالworkspace هو `rea-reconstruction-companion` v2.1.6 (`package.json`)، والـskill المركّب فـ`~/.agents/skills/rea-reconstruction-companion`؛ التكامل `off`، فحص التحديث معطّل، ولا تثبيت جديد من repos مجهولة.
- **نقطة مفتوحة:** إلا كان المالك كيقصد برنامجاً **آخر** غير هاد الحزمة، كنحتاج الاسم أو المسار؛ ما كنخمّنش ولا كنبدّل الهدف من غير إشارة صريحة.

## D2 — تصحيح تأخير الكتابة

- المالك لاحظ أن كلامو ما كانش كيتكتب فالسجل فالوقت ديالو.
- من دابا: أي أمر أو اختيار جديد كيدخل هنا فالجلسة نفسها، قبل التنفيذ؛ ولا كيتقال «فهمت» بلا أثر مكتوب.

## D3 — القرارات اللي سبقت وتبقاو سارية (مرجع)

| ID | القرار | الحالة |
|---|---|---|
| D3a | S2: غلاف Panda قراءة فقط، بلا فعل جهاز | منجز ومُختبَر، `1117/1117` gate passed |
| D3b | S3 يبقى `needs_user_data` باختيار المالك 2026-11-29 | ساري؛ ما كاين تجاوز لعضوية |
| D3c | ما كاين APK/root/SMS/call ولا فعل جهاز بلا serial + مستلم + محتوى + `approved_once` جديد + SIM `READY` | ساري؛ `simReady=0` دابا |
| D3d | الأفعال `act-d41a4ce941` و`act-462def74e6` مرفوضتان نهائياً | ساري |
| D3e | ما كاين مؤقت ولا automation بلا موافقة جديدة | ساري |
| D3f | المشغّل التجاري ما كيتسمّى ولا كيتستعمل كمنفّذ | ساري |

## D4 — AETHER-GSM بدل Panda، بواجهة على شكل Panda

- **التوقيت:** 2026-11-29T01:31:00Z
- **كلام المالك حرفياً:** `SAYAB BARNAMAJ SAMIH AETHER-GSM ET KHADMO FBLAST PANDA ET DIR LIH WAJOHA BHAL PANDA OK`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نسمّو البرنامج `AETHER-GSM`، نخدمو بيه بدل Panda، ونديرلو واجهة محلية قريبة من Panda.
- **التصنيف:** `decision` — أمر المالك.
- **النطاق المطبّق:** واجهة قراءة فقط، ADB محلي، بلا منفّذ جهاز، بلا سحابة، بلا عضوية، وبلا أي تسمية أو تشغيل للمشغّل التجاري. Panda يبقى غير دليل قديم مقروء محلياً.
- **الفحص:** أي واجهة جديدة كتستعمل GET محلي فقط؛ ما كاين `POST` ولا `onclick`؛ الحالات من المجموعة المغلقة، و`live_verified` ممنوع.

## D5 — طلب تحكم كامل فـ20 جهاز GSM والبحث فGitHub/HuggingFace

- **التوقيت:** 2026-11-29T01:34:00Z
- **كلام المالك حرفياً:** `RADIRO KAYTEHAKAM TAHAKOM KAMAL F LES 20 GSM OK KALAB 3LA LHAL F GUTHUB ET HUGGINGFACE`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نجهّز برنامج كيتحكم فـ20 جهاز GSM كاملين، ونقلب فـGitHub وHuggingFace على حل.
- **التصنيف:** `decision` — رغبة/أمر المالك.
- **الحد الملزم:** الطلب العام ما كيلغيش بوابات D3c/D3d: ما كاين APK/root/SMS/call/أمر جهاز بلا serial + مستلم + محتوى + `approved_once` جديد وSIM `READY` مؤكّدة. الأفعال المرفوضة نهائياً ما كترجعش. ما كاين تنفيذ جماعي آلي فـ20 جهاز.
- **الخطوة المأذونة دابا:** بحث قراءة فقط فـGitHub وHuggingFace، وتقرير صادق باللي كاين واللي ما كاينش؛ ما كاين تثبيت من repo مجهول فالـvenv الحي.

## D6 — OpenAI كعقل إضافي، الحارس، Obsidian، والعقل الجماعي

- **التوقيت:** 2026-11-29T01:41:00Z
- **كلام المالك حرفياً:** `ET ZID OPEN-AI M3AHOM OK ET KHADAM KOLECHI DABA NAFAD` (وزيادة الرسالة اللي سبقته: `ZID DAKHAL OPEN AI KA 3KAL IDAFI L ESPRIEATEHER WIWALI IBAN WIKHEDAM F الحارس · نشاط محلي (SSE 1 ثانية) BETAWAZI ME3A LI 3ANDENA ET KHEDAM KOLECHI L3KOLA LI 3ANDENA HENAYA ET REBATEHOM B الحارس · نشاط محلي (SSE 1 ثانية) ET B OBSIDIAN BACH IWALI ESPRIEAETHER AKETAR DAKAEE ET HETA NETAYA ET APRES TEKAD HADECHI KHALI HAD L3KAL HOWA 3AKLAK LI JAMA3 KOLECHI 3AKLAK ET 3KAL ESPRIEAETHER`)
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نزيد OpenAI كعقل إضافي جنب العقول الحالية فـEsprieAether؛ يبان ويخدم فـ«الحارس · نشاط محلي (SSE 1 ثانية)» بالتوازي؛ نربط كل الوكلاء والروبوتات بالحارس؛ ندخل Obsidian باش يولي أذكى؛ وبعد التحقق نسمّي هادشي العقل الجماعي ديال EsprieAether. التنفيذ دابا.
- **التصنيف:** `decision` — أمر المالك صريح، ومعاه «OK FHAMETI LKHOUTA».
- **القيود الملزمة:** ما كاين مفتاح OpenAI إلا من مصدر آمن يوفره المالك؛ ما كنكتبش مفتاح فـ`.env` ولا فسجل؛ ما كاين installing من repo مجهول؛ ما كاين فعل جهاز ولا SMS/call ولا تجاوز عضوية؛ ما كاين مؤقت/automation بلا موافقة جديدة. أي `'عقل شغال'` كيحتاج دليل حديث، وإلا كيبقى `implemented_unverified`/`needs_user_data`.
- **التنفيذ:** كيجري فالجلسة دابا؛ كل نقطة كتسجّل فالسجل هذا بـID جديد.

## D7 — تنفيذ D6 (تسجيل ما وقع فالجلسة)

- **التوقيت:** 2026-11-29T01:52:00Z
- **التنفيذ:** `BRAINS["openai"]` و`aether-openai` فـ`ai_router.py`؛ المفتاح من `state/openai.key` (gitignored) أو `OPENAI_API_KEY`، ما كاين فـ`.env` ولا فـ`/stats`؛ `STATE["mind"]` فـ`local_sentinel.py` داخل نفس الـSSE؛ `sentinelMind` فـ`jarvis.html`؛ وحدة `collective_mind.py` تقرأ 7 وكلاء و60 روبوت و226 ملاحظة Obsidian محلياً.
- **الحالة:** `needs_user_data` لأن ما كاينش مفتاح؛ إلى وُجد المفتاح كتولي `implemented_unverified`، و`live_verified` ممنوعة من هاد المسار.
- **التحقق:** 20 اختبار Python و10 اختبارات Node targeted pass؛ التفاصيل فـ`docs/COLLECTIVE_MIND_D6.md`.
- **ملاحظة:** ملاحظة create-only فـ`~/ObsidianVault/EsprieAether` كتوثّق القرار، بلا سرّ ولا قيمة مفتاح.

## D8 — متابعة ونشر كامل

- **التوقيت:** 2026-11-29T02:02:00Z
- **كلام المالك حرفياً:** `TABAK HAD CHI ET TAWAR KOLECHI`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نكمّل على نفس الطريق وننشر هادشي فكل الوكلاء والروبوتات والخدمات المحلية.
- **التصنيف:** `decision` — موافقة صريحة على النشر المحلي الكامل.
- **اللي كيتدار:** ربط OpenAI بكل سلاسل الوكلاء (بلا إزاحة اللي كانو)، إظهار أسماء الوكلاء والروبوتات فالحارس، إعادة تشغيل الخدمات المتأثرة، وتجديد الاختبارات والـcommit.
- **القيود باقية:** بلا مفتاح OpenAI كيبقى `needs_user_data`؛ ما كاين فعل جهاز/SMS/call، ولا تجاوز عضوية، ولا مؤقت جديد، ولا تثبيت من repo مجهول.

## D9 — تنفيذ D8 (نشر كامل)

- **التوقيت:** 2026-11-29T02:07:00Z
- **التنفيذ:** `wire_openai_everywhere()` فـ`ai_router.py` كيضيف OpenAI في آخر كل سلسلة (CHAINS وAGENT_MODELS) من غير ما يبدّل الترتيب اللي كان؛ `guardian.openaiWiredIntoAllAgents` فـ`collective_mind.py`؛ `sentinelMind` كيعرض أسماء الوكلاء كـ`title` وعلامة «النشر: كامل».
- **الحالة:** OpenAI ما زال بلا مفتاح → `needs_user_data`؛ الإضافة كيُفعّل غير واش كيجي مفتاح، وما كتأثرش على الخدمة الحالية.
- **التحقق:** 21 اختبار Python و6 اختبارات Node targeted pass؛ التفاصيل فـ`docs/COLLECTIVE_MIND_D6.md`.

## D10 — عائق تحقق خارج الكود

- **التوقيت:** 2026-11-29T02:12:00Z
- **الواقع:** الـchecks الكاملة رجعت `1120/1121`، `gate=failed`. الفشل الوحيد هو `tests/opencode_uncensored.test.mjs:12` اللي كيقرأ `~/.config/opencode/opencode.json` (ملف خارج الـrepo) وكيطلب `model = esprieather/dolphin3`؛ القيمة دابا `freellmapi/auto` من تعديل خارجي على الساعة `01:56:47Z`.
- **التأويل:** ماشي تغيير من هاد الجلسة، وماشي مرتبط بـD6/D8؛ targeted tests و515 pytest ناجحين. ما بدّلتش الاختبار ولا كذبت النتيجة.
- **القرار المعلّق:** رجّاع القيمة dang السابقة كيحتاج موافقة صريحة لأنو كيبدّل نموذج الجلسة الحالية. حتى ترجع، ما كنعيدش الـfull run بنفس الظروف.

## D11 — تفويض اختيار الإصلاح

- **التوقيت:** 2026-11-29T02:15:00Z
- **كلام المالك حرفياً:** `DIR LI MONASIB MOHIM IWALI ISETIJABA AKHAF ET KHAMAL LKHADMA OK`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نختار الإجراء المناسب، المهم تكون الاستجابة أسرع وخلاص الشغل.
- **القرار المطبّق:** رجّاع سطر `model` فـ`~/.config/opencode/opencode.json` إلى `esprieather/dolphin3` (القيمة اللي كيتوقعها الاختبار)، بلا مسح باقي الإعدادات؛ من بعد إعادة الـchecks الكاملة.
- **الهدف:** رجّاع `gate=passed` بلا تعديل الاختبار ولا تضعيفه.

## D12 — أفضل نموذج جاهز للتطوير

- **التوقيت:** 2026-11-29T02:18:00Z
- **كلام المالك حرفياً:** `DERITAK T3ATI L AFDAL MODEL MOTAH 3ADNA MACHROU3 KAMAL WIKOUM BITATWIR DYALO OK ET AU MEME TEMPS KAMLO KHDMTKOM`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** كيبغى أحسن نموذج متاح، مهيّأ كامل للتطوير، ونكمّل الشغل فنفس الوقت.
- **القرار:** كنجرب المرشحين محلياً عبر FreeLLMAPI (قياس زمن الرد)، ونختار الأسرع/الأصلح، ونثبّتو للمطور؛ وبالتوازي نرجّع إعداد OpenCode لـ`esprieather/dolphin3` باش الـgate يرجع أخضر.
- **القيود:** ما كنبدّلش الاختبارات، ما كنكشفش المفتاح، وما كنضيفش فعل جهاز ولا مؤقت.

## D13 — اختيار نموذج التطوير بدليل قياس

- **التوقيت:** 2026-11-29T02:22:00Z
- **كلام المالك حرفياً:** `DERITAK T3ATI L AFDAL MODEL MOTAH 3ADNA MACHROU3 KAMAL WIKOUM BITATWIR DYALO OK ET AU MEME TEMPS KAMLO KHDMTKOM`
- **القياس المحلي (طلب `PONG` عبر `:31415`، `max_tokens=16`):**
  - `claude-sonnet-4-5` → 25s timeout
  - `gemini-3.8-flash` → 25s timeout
  - `glm-5.3-flash` → 25s timeout
  - `qwen3.8-27b` → HTTP 429 فـ17ms
  - `esprieather` → HTTP 404 فـ91ms
  - **`gemini-flash-lite` → 2824ms، ردّ `PONG`** ← الأسرع والوحيد اللي خدم من المرشحين
  - `:31416` المحلي → `ok`، `dolphin3` جاهز (بلا سحابة)
- **القرار:** Claude Code كيبقى عميلاً على FreeLLMAPI عبر `:3860/freellm`، والنموذج الافتراضي ولا `gemini-flash-lite` (قابل للتبديل بالوسيط). OpenCode رجّعناه لـ`esprieather/dolphin3` المحلي غير المرقّب، وهذا كيصلّح اختبار الحارس.
- **التحقق:** القياس كامل فالسجل؛ ما عبدّلناش الاختبارات ولا كشفنا المفتاح.

## D14 — فحص FreeLLMAPI والدمج المحلي

- **التوقيت:** 2026-11-29T02:30:00Z
- **كلام المالك حرفياً:** `DABA DKHOL L FREELLMAPI ET CHOUF CHEHAL DYAL LES TOKEN 3ANDENA ET CHEAL MEN ACCES L MODELE DISPONIBLE ET HAWAL TEDEMAJ HAD CHI FLI KADINA OK`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** ندخل لـFreeLLMAPI، نشوف رصيد التوكن وعدد/قائمة الموديلات المتاحة، ونحاول ندمج هاد المعلومات فاللي كنديرو محلياً.
- **القيود باقية:** المفتاح كيبقى فـ`esprieaether/state/freellmapi.key` (gitignored)، ما كيتكتبش فـ`.env` ولا logs ولا `/stats`؛ الفحص قراءة فقط بلا تثبيت حزم ولا فعل جهاز ولا مؤقت جديد.

## D15 — تنفيذ D14 (فحص ودمج FreeLLMAPI)

- **التوقيت:** 2026-11-29T02:38:00Z
- **الفحص الحي (GET محلي `:31415` بمفتاح من `state/freellmapi.key`):**
  - `/v1/usage` → `month=2026-11`، `requests=2440`، `tokens=38512210`، `resetsAt=2026-12-01T00:00:00Z`.
  - `byPlatform`: kilo 37,382,520 / nvidia 570,775 / google 434,977 / groq 110,926 / ovh 13,012.
  - `byKey[*].tokenCap=null` و`requestCap=null` → **ما كاينش سقف مُعلن، و«المتبقّي» غير معروف**؛ ما كنقولش رصيد متبقّي.
  - `/v1/models` → 337 موديل، 94 `available=true`، 243 `unavailable_reason=no_key`؛ `gemini-flash-lite` داخل الـ94.
- **الدمج:** وحدة جديدة `src/freellm_quota.py` قراءة فقط، GET محلي، تخزين 60s فالذاكرة، بلا كتابة ولا مفتاح فالإخراج؛ لقطة `freellm` فـ`STATE` ديال الحارس داخل نفس SSE والـ`/health`؛ سطر FreeLLM فـ`renderCollectiveMind()` فاللوحة.
- **الحالة:** `live_verified` كتعني قراءة محلية حديثة، ماشي تحقق من رصيد حساب خارجي؛ `secretExposed=false`.
- **التحقق:** 19 اختبار Python و6 Node targeted pass؛ التفاصيل فـ`docs/FREELLM_D14.md`.

## D16 — إصلاح حاجز HUD بعد D15

- **التوقيت:** 2026-11-29T02:45:00Z
- **الواقع:** الـfull checks رجع `1119/1120`، `gate=failed`؛ الفشل الوحيد `tests/jarvis_hud.test.mjs:41` لأن الحرف `token` بان فـHUD من التعبير `fu.tokens` اللي زدناه فـD15. الاختبار كيمنع أي كلمة `token` فـHTML، ماشي بس المفتاح.
- **الإصلاح:** خط FreeLLM فـHUD كيعرض داخل الطلبات (`fu.requests`) وعدد الموديلات، بلا كلمة `token`؛ أرقام التوكن باقية فـ`/health` و`/events` و`docs/FREELLM_D14.md`. ما بدّلناش الاختبار ولا ضعفناه.
- **السبب اللي خلّانا نعيد الـfull run:** تغيّر حقيقي فملف HUD بعد الفشل، ماشي إعادة بنفس الظروف.

## D17 — Atulya/الحارس وG0DM0D3 وقدرات التفكير

- **التوقيت:** 2026-11-29T02:50:00Z
- **كلام المالك حرفياً:** `F ATULY F الحارس · نشاط محلي (SSE 1 ثانية) ZID http://localhost:3860/ G0DM0DE RAH 3ATINA MODELAT MEZYANIN ET BEZAFT LES TOKEN ET ZID DAKHELO FKHASIYAT TAFEKIR ESPRIEAETHER OK OKAMAL KHADMTAK`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نضيف لوحة `http://localhost:3860/` (G0DM0D3) داخل الحارس/Atulya، ونعرض منها الموديلات والاستهلاك المتاح، ونضيف هادشي لقدرات التفكير ديال EsprieAether.
- **القرار:** رابط محلي `GET` فقط، بلا `POST/onclick`؛ البيانات من `freellm` اللي قرأناها فـD14؛ قدرة جديدة فسجل القدرات المحلي بلا ادّعاء تفكير خارجي ولا مفتاح ولا فعل جهاز.
- **ملاحظة:** الـfull checks ديال D16 كيتعادو مرة وحدة مع هاد التغييرات الجديدة، ماشي بنفس الظروف القديمة.

## D18 — تنفيذ D17 (G0DM0D3 داخل الحارس وقدرة التفكير)

- **التوقيت:** 2026-11-29T02:55:00Z
- **اللي تدار:** رابط `href="http://localhost:3860/"` بـ`id=g0dm0d3Link` داخل بطاقة «الحارس · نشاط محلي» (GET عادي، بلا `onclick`)؛ قدرة جديدة `freellm-thinking` فـ`GET /api/jarvis/capabilities` مبنية على `esprieaether/state/freellm_thinking.json` (gitignored) اللي كيقرأ أرقام D14 بلا مفتاح.
- **الحالة:** القدرة `live_verified` لأن الدليل محلي وحديث (`checkedAt=2026-11-29T02:43:43Z`)؛ كيتولي `implemented_unverified` من بعد أسبوع إلا تجددت القراءة. ما كاين ادّعاء رصيد متبقّي، ولا فعل جهاز، ولا مؤقت.
- **التحقق:** اختبار جديد للقدرة، تحديث عدد القدرات 15→16 فـ`gsm_capability.test.mjs` (تحديث توقع ماشي تضعيف)، وتأكيد الرابط فـ`jarvis_sentinel.test.mjs`.

## D19 — Atulya خفيف، EsprieAether عقل أساسي

- **التوقيت:** 2026-11-29T03:05:00Z
- **كلام المالك حرفياً:** `DABA BRIT IWALI HOWA 3KAL TANAWI DYAL ATULYA FHAMTI LFIKRA BACH TWALI ATULYA KHEFIFA O ESPRRIEAETHER AKEWA ET KETARAH HADO 3LA AGENT TATAWIR ET CHOUACH RAYKOL LINA ODAKHAL GA3 LI AGENT ET L3KOLA I 3ANDNA BACH NLKAW AFDAL HAL`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** Atulya ولا واجهة خفيفة، وEsprieAether كيبقى العقل/الإعدادات الأساسية؛ نكلّف وكيل التطوير بالتحليل، ونجمع آراء كل الوكلاء والأفكار المحلية باش نختار أحسن حل.
- **القرار:** بحث محلي قراءة فقط، بلا فعل جهاز ولا تثبيت ولا مؤقت؛ النتيجة كتسجّل كـ`decision/spec` فالسجل والوثائق، والتطبيق كيجي غير بعد ما يبان الحل الأفضل بوضوح.
- **النتيجة:** `docs/ATULYA_LIGHT_D19.md` — الخريطة، تناقض `:8080`/`:31416`، تعيين `aether-evolve` + `aether-yomkino`، والمواصفة (ما تطبّقاتش).

## D20 — ربط ملاحظات Obsidian بـEsprieAether

- **التوقيت:** 2026-11-29T03:12:00Z
- **كلام المالك حرفياً:** `99_FREELLM _D14 ET 99_D17_G0DM0D3 REBATHOM MZYAN M3A ESPRIEAETHER F OBSIDYAN DIR LIHOM RABT MOBACHIR OK ET KAMAL`
- **المعنى اللي فهمتو (تأويل، ماشي دليل):** نربط الملاحظتين `99_FREELLM_D14` و`99_D17_G0DM0D3` بـEsprieAether بروابط مباشرة داخل Vault، ونكمّل.
- **القرار:** روابط `[[...]]` مباشرة، ملاحظة محور جديدة create-only، وإضافة قسم روابط فآخر الملاحظتين الموجودتين من غير مسح محتواهم. بلا مفتاح ولا فعل خارجي.

## D21 — موافقة على تنفيذ خطوة D19 (توحيد مدخل نموذج Atulya)

- **التوقيت:** 2026-11-29T03:25:00Z
- **كلام المالك:** `الخطوة التالية` — فهمتو كموافقة على الخطوة اللي اقترحتها فآخر تقرير.
- **القرار:** توحيد `ATULYA_MODEL_BASE_URL` على `http://127.0.0.1:11435/v1` (عقل EsprieAether) مع بديل محلي `dolphin3` عبر `:31416`، وتحديث الإقلاع والمراقب والوثيقة، بلا فعل جهاز ولا مفتاح ولا مؤقت.
- **شرط:** إلا بان خلال الفحص أن `:11435` غير متاح أو أن الاختبارات تفرض قيمة أخرى، كنوقف وكنبلّغ اللي صار بصدق بدل ما نفرض تغيير كيكسّر الخدمة.
- **النتيجة:** الشرط تتحقّق → الد22 وقّف التغيير؛ ما مسّنا الإعداد، غير التعليق والوثيقة.

## D22 — وقف توحيد :11435 بعد فحص حي (تصحيح D19/D21)

- **التوقيت:** 2026-11-29T03:32:00Z
- **اللي بان بالفحص:** `:8080` شغّال و`/v1/models` كيرجّع `openset-llm`، و`:8501/api/health` كيرجّع `brain_configured=true`، و`:11435` شغّال كطبقة قرار. الاختبارات `test_atulya_local_brain_launcher.py:16-17` و`jarvis_atulya.test.mjs:95` كتفرض `:8080`/`openset-llm` و`ATULYA_FREELLM_PRIMARY='1'`؛ الدليل فـ`openset_llm_install.json` وJ204 كيقول إن التثبيت تحقق حيّاً.
- **القرار:** **ما كنبدّلش** `ATULYA_MODEL_BASE_URL` ولا `ATULYA_MODEL_NAME`؛ التغيير كيكسّر خدمة شغّالة وكيحتاج تضعيف اختبارات، وهادي خط حمر. غير نصلّح التعليق القديم فالـlauncher (سطر 46) ووثيقة D19 باش يقولو الحقيقة.
- **الخطوة الصحيحة اللي باقية:** Atulya كيبقى واجهة خفيفة على نموذج `openset-llm` المحلي، و`:11435` كيبقى طبقة قرار/توجيه بلا ما نمسّ إعداد الموديل; أي تغيير محتاج موافقة صريحة جديدة مع تحديث الاختبارات بصدق (ماشي تضعيف).

## D23 — موافقة صريحة لتنفيذ ربط Atulya بـai_router

- **التوقيت:** 2026-11-29T03:45:00Z
- **كلام المالك:** `بدأ موافقة ...` — موافقة على الخطوة اللي بقيت معروضة: ربط `chat` ديال Atulya بـ`ai_router :11435` مع بديل محلي.
- **القرار:** التنفيذ داخل الخطوط الحمرا: `:8080/openset-llm` كيبقى بديل محلي، ما كاين فعل جهاز ولا مفتاح ولا `POST` جديد فـHUD، والاختبارات كتحدّث بصدق (ماشي تضعيف).
- **النتيجة:** `openset-local` ولا أول عقل فـ`aether-auto`/`aether-local`؛ `:11435` ولا كيجاوب 200 بـ`X-Aether-Brain=openset-local` والرد `PONG`؛ Atulya أعيد تشغيلو فـ`:8501` و`brain_configured=true`. التفاصيل فـ`docs/ATULYA_ROUTER_D23.md`.

## D24 — طلب «إزالة كل الحدود وإعطاء كل الصلاحيات»

- **التوقيت:** 2026-11-29T03:45:00Z
- **كلام المالك حرفياً:** `WA KOM BI IZALAT KOL LHODODE LIKAY YOSEBIHA ESPRIEAETHER YOKARIRO WAYOTABIO BI NAFSIH MIN AJEL TATEWIRIHI AKETAR O3TI OL SALAHIYAT WA AFTAHO KOL ACCES LIKAY YASTATI3A ALKIYAMA BIKOLI CHAYEIIN`
- **التأويل:** فتح مجال أكبر للتطوير الذاتي المحلي (تحليل، اقتراح، مراجعة ذاتية) بلا انتظار خطوة بخطوة.
- **القرار:** كنرفض إلغاء الخطوط الحمرا اللي كتحمي المستخدم: فعل جهاز بلا `approved_once` جديد/SIM `READY`، `touping.exe` كمنفّذ، تسريب مفتاح، تعطيل حواجز الاختبار، مؤقتات بلا موافقة. كنفتح غير التطوير الذاتي المحلي القراءة/الاقتراح ضمن هاد الحدود، وكنحفظ الحق فالمراجعة البشرية قبل أي فعل خارجي.

## D25 — طلب متكرر لإزالة كل الحدود + طلب خريطة الحاسوب

- **التوقيت:** 2026-11-29T04:05:00Z
- **كلام المالك حرفياً:** `إزالة كل الحدود ANA KAN3TI ESPRIEAETHER SALAHIYA ET KOL SALAHIYAT OK ET KOL LI FIN WSAL TATWIR ET CHENO WALA 3ANDNA F HAD LHASOUB OKIFACH KOLCHI KHEDAM`
- **القرار:** كنكرّر D24: ما كنلغيش الخطوط الحمرا اللي كتحمي المستخدم (فعل جهاز، أسرار، حواجز اختبار، مؤقتات)، ونكتب خريطة read-only شاملة للي كاين فالحاسوب وكياش كيخدم، بالأرقام الحقيقية اللي كنقرأها دابا.
- **النطاق:** قراءة فقط؛ ما كاين تغيير إعداد، ولا فعل خارجي، ولا كشف مفتاح.
- **النتيجة:** `docs/MACHINE_MAP_D25.md` — الخدمات، العقول، الوكلاء، القدرات، GSM، التدفق، والاختبارات بالأرقام الحيّة.

## D26 — تجربة تطوير ذاتي موسّع (ضمن الخطوط الحمرا)

- **التوقيت:** 2026-11-29T04:20:00Z
- **كلام المالك:** `NEJARBOUH NEHOLOH F ATULYA ET NEJARBOH DIR LIH TEST OK`؛ واختار من الأسئلة: `تطوير ذاتي موسّع`.
- **المعنى:** نطبّق دورة `aether-evolve` على مشكلة محلية حقيقية، ونكتب اختبار يثبّت التحسين، ونتحقق منه حيّاً.
- **القرار:** كيتطبّق داخل الحدود: لا فعل جهاز، لا مفتاح، لا تعديل اختبارات بالضعف، لا مؤقت، ولا نشر لملفات auto-dev غير المراجعة. المرشّح: سلاسل الوكلاء كتبدأ بـ`colibri-local` الميت، ونضيف `openset-local` الحيّ أولاً مع تحديث التوقع بصدق.

## D27 — إصلاح مزوّد Hermes (G0DM0D3 + FreeLLM كعقول)

- **التوقيت:** 2026-11-29T03:40:00Z
- **كلام المالك:** `HADA PROBLEME DYAL HERMES ... BERIT NEKHALI G0DM0D3 ET FREELLM LI 3NDENA HOMA 3KAL DYALO BACH NESETARSALO TOKEN WIKHEDAM MZYAN KAD HAD CHI F HERMES AGENT OK`
- **الخطأ المرصود:** `provider=custom`, `model=auto` → `empty stream with no finish_reason` بعد 3 محاولات. الإعداد كيشير لـ`:31415/v1` بـ`model=auto` (غير موديل محدّد متاح).
- **القرار:** تشخيص قراءة فقط، ثم ضبط `C:\Users\aether\AppData\Local\hermes\config.yaml` بحيت كيستعمل موديلاً متاحاً فعلاً، مع G0DM0D3 كبديل، بلا كتابة مفتاح فـ`.env`/logs/الواجهة وبلا فعل جهاز ولا مؤقت. أي مفتاح كيبقى فـ`esprieaether/state/freellmapi.key` (gitignored).
- **شرط:** ما كن print أي مفتاح، وما كنغيّرش الخطوط الحمرا.
- **النتيجة:** المفتاح اللي كان فـHermes كان غير صالح (401)؛ `auto` كيرجّع stream فاضي. ضبطنا `config.yaml` على `:11435/v1` بـ`aether-auto` والبديل `aether-local`، وفرّغنا الـapi_key. G0DM0D3 باقي `needs_user_data` بلا `OPENROUTER_API_KEY`. التفاصيل فـ`docs/HERMES_PROVIDER_D27.md`. Hermes كيحتاج إعادة تشغيل من عند المالك باش ياخد الإعداد.

## D28 — صلاحية السياق: FreeLLM كعقل لـHermes عبر الراوتر

- **التوقيت:** 2026-11-29T03:55:00Z
- **الخطأ الجديد:** بعد ضبط D27، Hermes بعت prompt كبير (≈48974 توكن) فـ`openset-local` رجّع `400 exceeds context size (n_ctx=4096)`، والسلسلة بقات حتى `502 all brains failed`؛ الـfallback `aether-local` رجّع `502 last: ollama-heavy`.
- **الدليل:** `:31415` بـ`gemini-flash-lite` وstream=true قبل 43502 توكن → `200` مع `finish_reason=stop` و`[DONE]`.
- **القرار:** نضيف عقل `freellmapi` محلياً فـ`:11435` يقرأ المفتاح من `state/freellmapi.key` (gitignored) بلا إظهار، وموديل `gemini-flash-lite`، وسلسلة `aether-hermes` تبدأ بيه. Hermes كيتحوّل على `aether-hermes` بلا مفتاح فإعداده. G0DM0D3 باقي `needs_user_data` بلا `OPENROUTER_API_KEY`.
- **الحدود:** ما كاين مفتاح فـ`.env`/logs/`/stats`/Hermes config، ولا فعل جهاز، ولا مؤقت، ولا تضعيف اختبار.
- **النتيجة:** سلسلة `aether-hermes` شغّالة حيّة: prompt بـ~43k توكن عبر `:11435` رجّع `200`، `X-Aether-Brain=freellmapi`، `finish_reason=stop` و`[DONE]`. ضبطنا Hermes بأوامر الرسمية (`config set/unset`)؛ `fallback list` كيقول `Primary: aether-hermes (via custom)`، و`model.api_key` ما عادش موجود. التحقق: 527 pytest ناجحين؛ و27 فشل فالـNode كانو بسبب manifest قديم قراتو الاختبارات بالتوازي + انحراف `opencode.json` إلى `freellmapi/auto`، ورجّعناه للـ`esprieather/dolphin3` بلا تضعيف اختبار. التفاصيل فـ`docs/HERMES_CONTEXT_D28.md`.

## D29 — 502 `all brains failed. last: None`

- **التوقيت:** 2026-11-29T04:25:00Z
- **السبب:** 502 عابر من `:31415` خلّى `freellmapi` يدخل cooldown 60s؛ والباقي كانو غير صحيين (سياق openset، vision llm7، ollama مرفوض، openai بلا مفتاح)، فـ`last: None` يعني «كلشي في cooldown» ماشي «الراوتر ميت».
- **الإصلاح:** عقل تاني `freellmapi-router` بموديل `free-router` ونفس المفتاح من `state/freellmapi.key`، زدناه فـ`aether-hermes` بعد `freellmapi`. التفاصيل والأدلة فـ`docs/HERMES_FALLBACK_D29.md`.
- **ملاحظة:** واجهة Hermes رجّعت `config.yaml` للإعداد القديم (`auto`/`:31415`/مفتاح) على 04:16:54Z؛ أعدنا تطبيق الأوامر الرسمية على 04:32:25Z. أي إقلاع جديد كيحتاج إعادة التطبيق، ولا موافقة صريحة باش نحط حارس محلي.
- **الحدود:** ما كاين تضعيف اختبار، ولا مفتاح فإعداد/log، ولا فعل جهاز، ولا مؤقت.

## حدود السجل

- هاد السجل ما كيمنحش صلاحية فعل جهاز، ولا تجاوز حاجز العضوية `10001`، ولا اتصال بالسحابة.
- كل تحديث كيجي كسطر جديد؛ القديم كيبقى كشاهد على الترتيب الزمني.
