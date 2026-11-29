# D25 — خريطة الحاسوب وكياش كيخدم (قراءة فقط)

التوقيت: 2026-11-29T04:05:00Z. الحالة: `live_verified` فاللي كيتقرأ حيّاً من المنافذ والملفات المحلية؛ `implemented_unverified`/`needs_user_data` فاللي ما عندوش دليل حيّ.

## 1) الخدمة الشغّالة دابا (فحص حيّ)

| المنفذ | العملية | الدور |
|---|---|---|
| 5000 | python | واجهة الويب / Flask |
| 5001 | python | سطح المكتب السحابي المحلي |
| 5038 | adb | خادم ADB محلي، قراءة فقط |
| 5100 | node | لوحة Jarvis وAPI (`/api/jarvis/capabilities`) |
| 5102 / 5103 / 5104 | python | integrations / kanban / homedock |
| 5105 | python | الصوت المحلي |
| 7860 | node | G0DM0D3 API |
| 8501 | python | Atulya، واجهة خفيفة بالدارجة |
| 8766 | python | الحارس SSE (1 ثانية) |
| 11435 / 11436 / 11437 | python | ai_router / orchestrator / agent_mesh |
| 31415 | FreeLLMAPI.exe | بوابة الموديلات |
| 31416 | python | الدماغ المحلي local-brain |
| 31501 | llama-server | عامل `dolphin3` |
| 3860 | node | HUD / G0DM0D3 |
| 8080 | wslrelay | محرك `openset-llm` المحلي |

**غير شغّالين:** `:5101` (dsh-bridge)، `:11434` (Ollama)، `:31502` (hermes3)، `:31503` (llama32uncensored). ما كنشغّلهمش بلا طلب.

## 2) العقول والموديلات

- `:11435` كيقول `brains=12, status=ok`. سلسلة `aether-auto` كتبدأ بـ`openset-local` (حيّ، ردّ `PONG`)، من بعدها colibri/cherry/ollama/llm7/groq/minimax، وOpenAI آخر السلسلة بلا مفتاح.
- FreeLLMAPI `:31415`: 337 موديل فالقائمة، **94 متاح**، 243 `no_key`. الاستهلاك شهر 2026-11: **2440 طلب** و**38,512,210 توكن مستهلك**؛ السقف غير مُعلن فالرصيد المتبقّي `unknown_no_cap_advertised`.
- `gemini-flash-lite` متاح وهو افتراضي Claude Code محلياً؛ OpenAI باقي `needs_user_data` حتى كيجي مفتاح صريح.
- Atulya كيمرّ دابا عبر `:11435` كطبقة قرار، وFreeLLM كطبقة موديلات، و`dolphin3`/`:8080` كبدائل محلية.

## 3) الوكلاء والروبوتات والمعرفة

- 7 وكلاء فـ`orchestrator.py`: evolve, general, market, quality, redteam, research, security — كلهم ظاهرين فالحارس.
- 60 روبوت فـ`robots_system.py`، موزّعين على 27 نظاماً (immune, circulatory, nervous, skeletal, reproductive…).
- 2921 مشاركة محلية فالـledger: atulya 2906 (99.5%) وclaude_code 15 (0.5%).
- Obsidian Vault: 230 ملاحظة، دورها `local_knowledge_only`، بلا شبكة.
- 16 قدرة فـ`GET /api/jarvis/capabilities`: local-brain, local-voice, barge-in, documentary-sources, secure-hud, brain-metrics, action-approval, local-egress-guard, local-learning, chat-auth, freellm-thinking, github-scout, doctor, rea, gsm-fleet, gsm-model-trial.

## 4) GSM / الأجهزة

- `AETHER-GSM` = `implemented_unverified`، `executed=false`، `actionsEnabled=false`.
- قراءة ADB محلية: 20 جهاز `online`، **`simReady=0`** (كل SIM `ABSENT` أو فارغة)، `root=false`، `termux=false`.
- ما كاين أي SMS/call/APK/root/فعل جهاز، ولا استعمال لـ`touping.exe`.

## 5) الحالة والاختبارات

- آخر فحص كامل: 1122/1122 Node، `gate=passed`؛ 523 pytest pass.
- الحارس `:8766/health`: `active=1, running=3, offline=1`؛ `networkContacted=false`، `deviceActionExecuted=false`.
- FreeLLM=fresh local read؛ `secretExposed=false` فـ`/health` و`/events` وHUD.
- Git: `ahead=0`، آخر كومّيت `J231` (auto-dev). ملفات `esprieaether/data/agent_*.json` و`autonome_evolve_state.json` تعديلات auto-dev غير مراجعة، مستبعدة من الكومّيتات.

## 6) كيفاش كيدور التدفق

```
HUD :3860  ──GET/EventSource──>  حارس :8766  ──>  STATE (mind + freellm)
     │
     └──> Atulya :8501  ──>  ai_router :11435  ──>  openset-local :8080
                                      │                └──> FreeLLM :31415
                                      ├──> orchestrator :11436 (7 وكلاء)
                                      └──> agent_mesh :11437 (60 روبوت)
```

كلشي loopback؛ ما كاين `POST` ولا `onclick` فـHUD، ولا مفتاح فالواجهة.

## 7) الحدود اللي كتحميك (ما كنشيلهاش)

- فعل جهاز/SMS/call/APK/root كيتطلب serial + مستلم + محتوى + `approved_once` جديد، وSIM `READY`.
- `touping.exe` ما كيتسمّى ولا كيتستعمل كمنفّذ.
- المفاتيح فـ`state/*.key` (gitignored) ما كتخرجش فـ`.env` ولا logs ولا `/stats`.
- ما كاين تضعيف للاختبارات، ولا تعطيل للحواجز، ولا مؤقت/automation بلا موافقة صريحة.
- `live_verified` كيتطلب دليل محلي حديث ≤7 أيام؛ غير هادشي كيتسمّى `implemented_unverified`.

الخلاصة: كاين خدمة مربوطة واختبار أخضر، ولكن «كل الصلاحيات بلا حدود» ماشي شي كنقدر نمنحو — هادشي كيخلي النظام يؤذيك أو يكذب عليك. التطوير الذاتي مفتوح داخل هاد الإطار فقط.
