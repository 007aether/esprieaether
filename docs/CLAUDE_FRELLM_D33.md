# D33 — Claude Code sur FreeLLM :31415

状态：`live_verified` pour le routage et les requêtes vérifiées le 2026-11-29 ; `implemented_unverified` pour l'ouverture de l'interface si le processus se ferme avant inspection visuelle. Aucune clé n'est incluse dans ce document.

## Commande demandée

```text
npx freellmapi setup-claude --url http://127.0.0.1:31415
```

`npx` n'étant pas dans le PATH, l'exécutable fourni a été utilisé : `.tools/node-v26.13.1/npx.cmd`, avec le PATH local ajouté. La clé a été lue uniquement depuis `esprieaether/state/freellmapi.key` (gitignored) et injectée comme `FREELLMAPI_API_KEY` dans le processus enfant ; elle n'a été ni affichée, ni passée en argument, ni écrite dans un journal, un `.env`, `/stats` ou le HUD.

## Déroulement

1. `--dry-run` sans clé : `No API key supplied` — aucun changement.
2. Commande demandée exécutée avec la clé du fichier sûr : `exit_code=0`, `Updated C:\Users\aether\.claude\settings.json`.
3. Vérification : `ANTHROPIC_BASE_URL=http://127.0.0.1:31415`, jeton présent et correspondant par hash à `state/freellmapi.key`, `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1`.
4. `freellmapi doctor claude --url http://127.0.0.1:31415 --timeout 30000` → `exit_code=0`, `OK claude: routed`, passerelle `v0.4.1`.
5. Sonde `/v1/messages` (format Anthropic, clé du fichier sûr) :
   - `model=auto` → HTTP 502.
   - `model=gemini-flash-lite` → HTTP 200, texte `PONG`.
   - `model=free-router` → HTTP 200, texte `PONG`.
   - `model=claude-sonnet-4-5` et `glm-5.3-flash` → HTTP 200 sans texte exploitable dans la réponse.
   - `model=fusion` → délai dépassé ; `gemini-3.8-flash` et `qwen3.8-27b` → HTTP 429.
6. `/v1/models` → 337 modèles, 94 `available=true` ; `auto`, `free-router`, `gemini-flash-lite` présents et disponibles.
7. `auto` étant en échec réel, la commande a été réappliquée avec `--model free-router` : `exit_code=0`.

## État final de `~/.claude/settings.json`

```text
ANTHROPIC_BASE_URL = http://127.0.0.1:31415
ANTHROPIC_MODEL = free-router
ANTHROPIC_DEFAULT_OPUS_MODEL = free-router
ANTHROPIC_DEFAULT_SONNET_MODEL = free-router
ANTHROPIC_DEFAULT_HAIKU_MODEL = free-router
CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY = 1
CLAUDE_CODE_AUTO_COMPACT_WINDOW = 104857
ANTHROPIC_AUTH_TOKEN = <présent, hash identique à state/freellmapi.key>
```

`free-router` est le routeur automatique de la passerelle : il est utilisé comme entrée par défaut parce qu'il répond réellement, tandis que la découverte automatique laisse les 94 modèles disponibles visibles/commutables dans Claude Code. Cela ne signifie pas que les 337 modèles répondent tous : 243 étaient `unavailable_reason=no_key`, et plusieurs ont renvoyé 429/timeout pendant la sonde.

## Ouverture

Aucun `claude` ou `claude-code` n'était dans le PATH, aucun téléchargement n'a été fait.

- Première tentative : `C:\Users\aether\AppData\Local\Claude-3p\claude-code-vm\2.1.330\claude` (sans extension) → `InvalidOperationException: le système ne trouve pas toutes les informations requises` ; aucun processus créé.
- Correction : `C:\Users\aether\AppData\Local\Claude-3p\claude-code\2.1.330\9424831ad51c\claude.exe` (version 2.1.330) → `Start-Process` réussi, `pid=17184`, processus `claude` toujours actif lors de la vérification.
- État honnête : le processus est lancé, mais `MainWindowHandle=0` et `MainWindowTitle` vide au moment de la vérification ; l'affichage d'une fenêtre n'a donc pas pu être confirmé visuellement. Si rien n'apparaît chez l'utilisateur, il faut le signaler plutôt que prétendre que l'interface est ouverte.

## Limites

- Aucun appareil GSM, SMS, appel, APK, root, minuteur ou tâche automatisée.
- Aucune clé dans la documentation, les journaux, `.env`, `/stats` ou le HUD.
- Aucun test affaibli ; `auto` n'a pas été présenté comme fonctionnel.
