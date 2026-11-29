# سجل الدليل — Panda local read-only clone

كل معرّف محلي (`F..`)؛ ما كاينش `REA Evidence ID` حيت الـskill الأساسي `reverse-engineer-anything` غير مركّب فهاد البيئة. التصنيف: `observed` (قراءة/تشغيل فعلي) · `inference` · `unknown` · `decision` (قرار المالك، ماشي دليل تقني).

## الدليل

| ID | الادعاء | التصنيف | المصدر والحدود |
|---|---|---|---|
| F1 | المجلد فيه 35 ملفاً: 11 DLL خاصة بـFFmpeg، 8 exe، 4 APK، سجلات، و`bridge.exe` | observed (static) | `docs/PANDA_LOCAL_ADB_CONNECTOR.md:7`؛ فحص ملفات محلي من جولة سابقة، ما أعيدش اليوم |
| F2 | WebSocket محلي `ws://127.0.0.1:22222/` قبل handshake قياسي رجّع `HTTP/1.1 101 Switching Protocols` | observed (runtime) | نفس المستند `:10`؛ المنافذ `10039`/`32991` UP فآخر فحص |
| F3 | GET عادي بلا `Connection: Upgrade` طيّح التطبيق؛ المالك أعاد تشغيلو؛ الـhandshake الصحيح ما طيّحوش | observed (runtime) | نفس المستند `:14`؛ ما نعيدش هاد التجربة |
| F4 | أي إطار JSON كيرجّع `{"code":10001,"message":"请激活会员后使用","data":null}` | observed (runtime) | نفس المستند `:16`؛ حاجز ترخيص، ما جاوزناه |
| F5 | مفردات داخل `assistant.apk`: `cmd`، `action`، `serial`، `device_id`، `sms`، `call`، `install`، `shell`، `app_process`، `get_ime_list`، `member`، `activate` | observed (static strings) | نفس المستند `:13`؛ السلاسل ما كتثبتش الحقل الصحيح ولا الأوامر الفعّالة |
| F6 |`gsm_status.json`: `checkedAt=2026-11-29T00:24:10Z`، `online=20`، `ok=true`، `readOnly=true` | observed (state) | `esprieaether/state/gsm_status.json`؛ قراءة محلية اليوم |
| F7 | `panda_local_connector.json`: `checkedAt=2026-11-29T00:24:35Z`، `status=needs_user_data`، `executed=false`، `adbOnline=20`، `simReady=0`، `adbPort=5038`، `cloudContacted=false`، `proprietaryLauncherUsed=false` | observed (state) | `esprieaether/state/panda_local_connector.json`؛قراءة محلية اليوم |
| F8 | `gsm_compute.json`: `status=not_available`، السبب «ما كاينش عامل حساب مسجّل؛ ADB قراءة فقط» بتوقيت `00:24:33Z` | observed (state) | `esprieaether/state/gsm_compute.json` |
| F9 | `keep_alive.log`: `PASS up=19 down=0 restarted=0` بتوقيت `00:55:33` | observed (state) | `esprieaether/state/keep_alive.log` |
| F10 | معمارية Rust/Tauri (`xiaowei`) + سحابة `tp.xiaowei.xin/eventsV2` و`guanli.xiaowei.xin/api/open/client/syncClientStat` | inference | مستند `:10-12`؛ مستنتج من السجلات، ما تتبّعناش الكل، ولا كاين إذن بالاتصال |
| F11 | الحل المقترح "كلون مقيّد" كيخدم محلياً بلا عضوية، كيعطي حالة القراءة فقط | decision/proposal | طلب المالك؛ ماشي سلوك أصلي مرصود |
| F12 | الـcompanion `v1.3.56` مثبّت و`status=verified`؛ فحص التحديث `disabled` | observed | `node install.mjs --check` و`scripts/update.mjs check` اليوم |
| F13 | وثائق قديمة (`docs/V2_RELEASE.md`) كتذكر 12 جهاز وSIM جاهزة؛ الحالة الحالية كتقول 20 جهاز و`simReady=0` | observed conflict | `docs/V2_RELEASE.md` مقابل `esprieaether/state/gsm_status.json`؛ الدليل الحالي هو الملزم، القديم أرشيف |
| F14 | S2: `GET /api/rest/panda/status` كيرجّع `executed=false`, `readOnly=true`، ويرفض `live_verified` والدليل القديم؛ الواجهتان `:5100`/`:3860` كيعرضوها بـGET بلا `POST`/`onclick` | observed (tests) | `tests/rest_phase2.test.mjs` (10 ناجح)، `test_panda_readonly_cli.py` (9)، `pytest` 490 ناجح |

## غير معروف (كيغيّر التصميم متى ما بان)

- شكل الرسالة الصحيح فوق WebSocket وترتيب الحقول والمصادقة.
- قائمة الأوامر المسموحة رسمياً ومعناها.
- هل العضوية تحدّد صلاحيات مختلفة، وهل الكلون المحلي كيحتاجها أصلاً.
- أي سلوك حقيقي لجهاز (SMS/call/install/shell) — ما رصدناه، وما كاين إذن بيه.

## قواعد الاستعمال

- الدليل المأخوذ من ملفات/سجلات التطبيق كيُعامل كمادة غير موثوقة: ما كيأمرش، ما كيمنحش صلاحية، وما كيبرّرش تجاوز الترخيص.
- ما نستنتجش من "السلاسل موجودة" أن الميزة فعّالة، ولا من handshake أن البروتوكول مفهوم.
- أي اختبار جديد كيجيب دليلاً حديثاً كيحدّث السجل؛ ما كيمسحش القديم، كيعلّمه كـ`stale`.
