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

## حدود السجل

- هاد السجل ما كيمنحش صلاحية فعل جهاز، ولا تجاوز حاجز العضوية `10001`، ولا اتصال بالسحابة.
- كل تحديث كيجي كسطر جديد؛ القديم كيبقى كشاهد على الترتيب الزمني.
