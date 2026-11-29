# مواصفة الكلون المقيّد — Panda local read-only clone

الحالة: `implemented_unverified` للجزء الموجود و لـS2 اللي تنفّذ بطلب صريح من المالك، و`needs_user_data` للتكافؤ مع بروتوكول Panda. ما كيأذنش بأي فعل جهاز.

## 1) أول slice مفيد

- **الفاعل**: المالك/المشغّل المحلي.
- **المدخل**: تشغيل `python esprieaether/src/panda_local_connector.py --write` أو قراءة لوحة HUD المحلية.
- **الشروط المسبقة**: ملف `state/gsm_status.json` موجود وعمره ≤ 7 أيام.
- **التسلسل**: قراءة الدليل → حساب `adbOnline`/`simReady` → تطبيق بوابات `approved_once`/SIM → كتابة `state/panda_local_connector.json` → عرض الحالة.
- **النتيجة النافعة**: تقرير صادق فيه `status` و`executed=false`، بلا أي أثر على أي جهاز.
- **الحد**: ما كيختبرش العضوية، ما كيحكيش على السحابة، ما كينفّذش أمر.

## 2) المتطلبات ومعايير القبول

| ID | المتطلب | معيار القبول (Given/When/Then) | الدليل | الحالة |
|---|---|---|---|---|
| R1 | القراءة من مصادر محلية مسموحة فقط | Given ملف `gsm_status.json`，When نحسب الحالة，Then ما كاين أي اتصال بالسحابة ولا بالمشغّل التجاري | F6,F7 | implemented |
| R2 | طزاجة الدليل ≤ 7 أيام وتسامح 5 دقائق للمستقبل | Given دليل أقدم من 7 أيام，When نحسب，Then `evidenceFresh=false` و`status=needs_user_data` | F6,F7 | implemented |
| R3 | الأرقام من الدليل لا من التخمين | Given `online=20` و0 جهاز `SIM READY`，When نكتب التقرير，Then `adbOnline=20` و`simReady=0` و`readySerials=[]` | F6,F7 | implemented |
| R4 | مفردات الحالة مغلقة | Given أي نتيجة，When نختار `status`，Then كيكون واحداً من `live_verified|implemented_unverified|not_available|needs_user_data`；و`live_verified` ممنوع فهاد الوحدة | F7, BRIEF | implemented |
| R5 | بوابة الفعل | Given طلب بلا `approved_once` أو بـ`simReady=0` أو بمستلم/محتوى غائبين，When نستدعي `prepare()`，Then `blocked` و`sent=false` و`executed=false` | F7, decision | implemented |
| R6 | رفض نهائي | Given `act-d41a4ce941` أو `act-462def74e6`，When نغلق الطلب，Then `denied` بلا إعادة محاولة | decision | implemented |
| R7 | موافقة واحدة صالحة مرة واحدة | Given أكتر من طلب معلّق بلا `approvalId`，When نحلّ،Then رفض بالغموض؛ و`approved_once` كيتستهلك مرة واحدة | decision | implemented |
| R8 | HUD للقراءة فقط | Given عرض الحالة，When نحدّث الواجهة，Then GET محلي بلا `POST` ولا `onclick`；النطق بـGET `/local-voice/say?text=…&language=auto` | F14, BRIEF | implemented |
| R9 | تدقيق بلا أسرار | Given أي طلب/رفض，When نسجّلو，Then `action_audit.jsonl` فيهActor والوقت والنتيجة بلا مفاتيح ولا بيانات خاصة | decision | implemented partially |
| R10 | تكافؤ WebSocket مع Panda | Given إطار JSON على `:22222`，When نرسلو，Then نعرف المخطط الصحيح... متوقف على تفعيل العضوية؛ ما كاين اختبار مقبول دابا | F2,F4,F5 | `needs_user_data` |

## 3) حالات متتالية (consequential states)

| البداية | المدخل | الحاجز | الحالة الجديدة | الأثر/النتيجة المرئية | الدليل |
|---|---|---|---|---|---|
| لا يوجد ملف | أي طلب | غياب الملف | `needs_user_data` | تقرير بلا أرقام | F7 |
| دليل قديم > 7 أيام | طلب scan | طزاجة | `needs_user_data` | `evidenceFresh=false` | F7 |
| دليل حديث，`simReady=0` | طلب فعل | SIM | `blocked` | `executed=false` | F7 |
| دليل حديث + موافقة صريحة + SIM READY | طلب فعل | بوابات | `implemented_unverified` | ما زال `sent=false` | F7 |
| أي فعل مرفوض | ID مرفوض | قرار المالك | `denied` | بلا إعادة محاولة | decision |
| عضوية مفعّلة + مخطط موثّق | إطار WebSocket | ترخيص | مجهول | لا نكتب `live_verified` بلا دليل حديث | F4 |

## 4) المعمارية المقترحة (ماشي معمارية Panda الأصلية)

- `EvidenceReader`: يقرأ `state/gsm_status.json`؛ يرفض الدليل القديم؛ ما كيبدأ أي عملية.
- `ApprovalGate`: يتحقق من `approved_once`، الـserial، المستلم، المحتوى، وSIM `READY`، ويرفض الـIDs المحظورة.
- `StatusWriter`: يكتب `state/panda_local_connector.json` بالمفردات المغلقة؛ `executed` كيبقى `false`.
- `HudAdapter` (S2 منفّذ): `panda_readonly_cli.py` للقراءة المحلية، `GET /api/rest/panda/status` فـ`api/server.mjs`، وعرض فـ`:5100` و`:3860` بـ`fetch(..., { cache: 'no-store' })`؛ ما عندوش صلاحية كتابة ولا تنفيذ.
- **الحدود**: ما كاين منفّذ device، ما كاين عميل سحابة، ما كاين تشغيل للمشغّل التجاري.

معمارية Panda الأصلية (استنتاج F10) كتبقى منفصلة: Rust/Tauri + WebSocket محلي + سحابة. ما كنستعملش هاد الاستنتاج كمتطلب تصميم.

## 5) نموذج البيانات (الحالة الحية دابا)

```json
{
  "status": "needs_user_data",
  "ok": false,
  "executed": false,
  "checkedAt": "2026-11-29T00:24:35Z",
  "reason": "aucune SIM READY prouvée localement",
  "endpoint": { "transport": "local_adb_loopback", "adbPort": "5038",
                "readOnly": true, "cloudContacted": false,
                "proprietaryLauncherUsed": false, "deviceActionExecuted": false },
  "fleet": { "checkedAt": "2026-11-29T00:24:10Z", "evidenceFresh": true,
             "adbOnline": 20, "simReady": 0, "readySerials": [] }
}
```

## 6) خطة التحقق

- المجموعة الحالية: `esprieaether/tests/test_panda_local_connector.py` (9)، `test_panda_readonly_cli.py` (9)، `pytest esprieaether/tests -q` → 490 ناجح، `tests/rest_phase2.test.mjs` (10) و3 ملفات HUD/Node (16) ناجحين.
- المرجع المستقل للنتائج (`oracle`): القراءة المباشرة لـ`state/gsm_status.json`؛ ما كنقبلش اختبار كيحدّد توقّعو بنفسو.
- الحالات الإلزامية: دليل قديم، `simReady=0`، طلبات متعددة بلا `approvalId`، ID مرفوض، محتوى/مستلم ناقص، محاولة تشغيل منفّذ.
- ما كاين أي اختبار كيسمّي المشغّل التجاري كمنفّذ، ولا كيتصل بالسحابة، ولا كينفّذ على جهاز.

## 7) الطريق (roadmap)

| المرحلة | النتيجة | المتطلبات | العائق | الحالة |
|---|---|---|---|---|
| S0 | رابط محلي + اختبارات + وثيقة | R1-R7 | — | منجز (J205) |
| S1 | هاد المواصفة وسجل الدليل | كلشي | — | منجز الآن |
| S2 | غلاف CLI/HUD قراءة فقط + اختبارات | R8,R9 | — | منجز الآن (طلب صريح: «دير S2 دابا») |
| S3 | تكافؤ WebSocket مع Panda | R10 | تفعيل العضوية أو مواصفة رسمية | `needs_user_data` |
| S4 | أي فعل حقيقي على جهاز | R5-R7 | serial + مستلم + محتوى + `approved_once` + SIM `READY` | ممنوع دابا |

## 8) مؤجّل وغير مأذون

- نسخة كاملة من التطبيق التجاري، السحابة، تثبيت APK، root، SMS/call، توسيع RAM، أو أي مؤقت/automation.
- أي محاولة لكسر `请激活会员后使用`.

## 9) نقطة الاستئناف

- الوضع: S2 منفّذ ومُختبر؛ الموضوع Panda local read-only subsystem، الدليل=محلي فقط، companion `verified`، الـREA الأساسي غائب.
- أكبر سؤال مؤثّر: هل المالك بغى S3 (تكافؤ WebSocket بعد تفعيل العضوية)؟ ما كنختارش من غير إشارة.
- الخطوة الصغيرة الموالية: مراجعة هاد الملف؛ S3 كيحتاج تفعيل العضوية أو مواصفة رسمية، وS4 كيحتاج serial + مستلم + محتوى + `approved_once` + SIM `READY`.
