# رابط Panda المحلي — قراءة وتحضير فقط

الحالة: `implemented_unverified`. ما كاينش تنفيذ جهاز، ما كاينش `live_verified`.

## 1) الهندسة العكسية (قراءة فقط)

المجلد `C:\Program Files (x86)\panda_android` فيه 35 ملفاً: 11 DLL (FFmpeg)، 8 exe، 4 APK، سجلات، و`bridge.exe`.

اللي تبيّن من السجلات و`bridge.exe` وAPK (بلا تشغيل):
- معمارية Rust/Tauri (`xiaowei`) مع **WebSocket محلي** على `ws://127.0.0.1:22222/`؛ handshake صحيح رجّع `HTTP/1.1 101 Switching Protocols`.
- منافذ محلية أخرى رصدت فالعملية: `10039`، `32991`، `59599`.
- سحابة: `tp.xiaowei.xin/eventsV2` و`guanli.xiaowei.xin/api/open/client/syncClientStat`.
- مفردات بروتوكول JSON داخل `assistant.apk`: `cmd`، `action`، `serial`، `device_id`، `sms`، `call`، `install`، `shell`، `app_process`، `get_ime_list`، `member`، `activate`.
- التطبيق هشّ: GET عادي للمنفذ `22222` يطيّحو بـ`MissingConnectionUpgradeHeader`. أُعيد تشغيله من طرف المالك، و握手 صحيح ما طيّحوش.

**حاجز الترخيص:** أي إطار JSON كيرجّع `{"code":10001,"message":"请激活会员后使用","data":null}` = «فعّل العضوية قبل الاستعمال». الطريق 1 كيتنتظر تفعيل بحساب المالك من الواجهة الرسمية. ما حاولت نكسر ولا نتجاوز الحاجز.

## 2) الطريق 2 — الرابط المحلي

الملف: `esprieaether/src/panda_local_connector.py`. كيستعمل غير `adb.exe` الموجود أصلاً على `:5038` عبر `gsm_bridge.py`، بقراءة فقط.

قيود مطبّقة:
- `approved_once` صريح ومرتبط بنفس الفعل؛ ما كيتعادش استعمال موافقة قديمة.
- بلا `approvalId`، طلب واحد معلّق غير مقبول كيما بزربة من طلبات (ambiguity).
- الأفعال المرفوضة `act-d41a4ce941` و`act-462def74e6` مرفوضة نهائياً.
- SIM `READY` كيجيب من دليل ADB حديث ≤ 7 أيام؛ المستلم والمحتوى صريحان.
- ما كاين أي `argv`، ولا أمر، ولا منفّذ، ولا لمس للمشغّل التجاري، ولا اتصال بالسحابة.

النتيجة ديال `prepare()` كتكون ديما `sent=false` و`executed=false`، حتى إلا كانت كل البوابات مفتوحة. الحالة القصوى `implemented_unverified`.

التشغيل:
```
python esprieaether/src/panda_local_connector.py --write
python -m unittest esprieaether/tests/test_panda_local_connector.py -v
```

## 3) اللي باقي

- تفعيل العضوية من عند المالك باش نعرف شكل الرسالة الصحيح فوق WebSocket (الطريق 1).
- ولا تزويد منفّذ محلي موثّق من طرف المالك، مع رقم جهاز ومستلم ومحتوى صريحين، و`approved_once` جديد فكل مرة (الطريق 2).
- إلى بغيت فعل حقيقي: كنحتاج طلب صريح منك فالوقت ديالو، بـSIM `READY` مؤكّدة.
