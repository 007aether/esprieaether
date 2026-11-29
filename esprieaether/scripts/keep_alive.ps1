# SUNNAVOK 24/7 supervisor — local only, no secrets, no network install.
# Restarts only what is down. Singleton via named mutex.
# Ports deliberately NOT in $services (do not supervise, do not kill):
#   :5101  dsh_bridge.py — owned by its own process, /health reports dsh_running=false.
#   :31501/:31502/:31503  children spawned by local-brain :31416 (model workers),
#          they must die/restart with their parent, never be started separately.
# Startup entries (.bat, .lnk, .cmd) all go through start_esprieaether_247.ps1,
# which owns the SUNNAVOK_STARTUP_GATE mutex before spawning this supervisor.
param([switch]$Once)

$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$base = Join-Path $root 'esprieaether'
$vendor = Join-Path $root 'GITHUB_IMPORT\Atulya-Tantra'
$py   = Join-Path $base '.venv\Scripts\python.exe'
$node = Join-Path $root '.tools\node-v26.13.1\node.exe'
$adb  = 'C:\Program Files (x86)\panda_android\tools\adb.exe'
$logDir = Join-Path $base 'state'
$logFile = Join-Path $logDir 'keep_alive.log'
$interval = [int]($env:SUNNAVOK_KEEPALIVE_INTERVAL -as [int])
if ($interval -lt 10) { $interval = 60 }
# Un seul timeout client pour Jarvis et Atulya : aucun appel n'attend 180s ou 900s.
$localTimeout = [int]($env:ESPRIE_LOCAL_TIMEOUT -as [int])
if ($localTimeout -lt 30) { $localTimeout = 120 }
# Le routeur local file les appels sur un seul slot : sa file doit être un peu
# plus courte que le timeout client, sinon le client abandonne avant le 429.
$queueTimeout = [int]($env:LOCAL_BRAIN_QUEUE_TIMEOUT -as [int])
if ($queueTimeout -lt 30) { $queueTimeout = $localTimeout - 20 }
# Plafond global d'un tour de chat : le petit modèle local ne doit jamais
# laisser la conversation pendre 80 s ni répondre « réessayez » sans état.
$turnTimeout = [int]($env:ATULYA_TURN_TIMEOUT -as [int])
if ($turnTimeout -lt 12) { $turnTimeout = 12 }
if ($turnTimeout -gt 120) { $turnTimeout = 120 }
# Chaque tentative de génération est plus courte que le tour entier : en cas de
# blocage du petit modèle, la seconde tentative part avec un prompt allégé.
$attemptTimeout = [int]($env:ATULYA_ATTEMPT_TIMEOUT -as [int])
if ($attemptTimeout -lt 3) { $attemptTimeout = 6 }
if ($attemptTimeout -gt $turnTimeout) { $attemptTimeout = $turnTimeout }
# Une seule voix par défaut : Atulya répond. L'ancien daemon vocal JARVIS reste
# disponible uniquement si le propriétaire le demande explicitement (=1).
$legacyVoice = $env:ESPRIE_LEGACY_VOICE -eq '1'

$createdNew = $false
$mutex = [System.Threading.Mutex]::new($false, 'SUNNAVOK_KEEPALIVE_7X24', [ref]$createdNew)
if (-not $createdNew) { Write-Output 'SUNNAVOK keep-alive is already running.'; exit 0 }

New-Item -ItemType Directory -Force -Path $logDir | Out-Null
if ((Test-Path $logFile) -and ((Get-Item $logFile).Length -gt 1MB)) {
    Copy-Item $logFile ($logFile + '.1') -Force
    Clear-Content $logFile
}

function Log([string]$message) {
    $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $message
    Add-Content -Path $logFile -Value $line -Encoding UTF8
    Write-Output $line
}

function Test-Port([int]$port) {
    $client = [Net.Sockets.TcpClient]::new()
    try {
        $iar = $client.BeginConnect('127.0.0.1', $port, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne(500)) { $client.EndConnect($iar); return $true }
        return $false
    } catch { return $false } finally { $client.Close() }
}

function Test-Http([int]$port, [string]$path) {
    try {
        $r = Invoke-WebRequest -Uri ("http://127.0.0.1:{0}{1}" -f $port, $path) -UseBasicParsing -TimeoutSec 4
        return [int]$r.StatusCode -lt 500
    } catch { return $false }
}

function Stop-PortOwner([int]$port) {
    $line = netstat -ano | Select-String (":{0}\s+.*LISTENING" -f $port) | Select-Object -First 1
    if (-not $line) { return }
    $owner = ($line.Line -split '\s+')[-1]
    if ($owner -and $owner -ne '0') {
        Stop-Process -Id ([int]$owner) -Force -ErrorAction SilentlyContinue
        Log "STOP owner of :$port (PID $owner) before restart"
        Start-Sleep -Milliseconds 800
    }
}

function Start-Managed([hashtable]$svc) {
    $backup = @{}
    if ($svc.ContainsKey('Env') -and $svc.Env) {
        foreach ($key in $svc.Env.Keys) {
            $backup[$key] = [Environment]::GetEnvironmentVariable($key)
            [Environment]::SetEnvironmentVariable($key, [string]$svc.Env[$key])
        }
    }
    $argList = @()
    if ($svc.ContainsKey('Args') -and $svc.Args) {
        $argList = @($svc.Args | Where-Object { $_ -ne $null -and $_ -ne '' })
    }
    try {
        $out = Join-Path $logDir ($svc.Name + '.out.log')
        $err = Join-Path $logDir ($svc.Name + '.err.log')
        if ($argList.Count -gt 0) {
            Start-Process -FilePath $svc.Exe -ArgumentList $argList -WorkingDirectory $svc.Cwd `
                -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err | Out-Null
        } else {
            Start-Process -FilePath $svc.Exe -WorkingDirectory $svc.Cwd `
                -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err | Out-Null
        }
    } finally {
        foreach ($key in $backup.Keys) {
            [Environment]::SetEnvironmentVariable($key, $backup[$key])
        }
    }
    Log ("START {0} (:{1})" -f $svc.Name, $svc.Port)
}

function Start-Tracked([hashtable]$svc) {
    try {
        Start-Managed $svc
        return $true
    } catch {
        Log ("START_FAILED {0} (:{1}): {2}" -f $svc.Name, $svc.Port, $_.Exception.Message)
        return $false
    }
}

$services = @(
    @{ Name='flask-web';      Port=5000;  Exe=$py;   Args=@('start_web_server.py'); Cwd=$base },
    # J202 — JARVIS OSINT minimal : présent mais pas supervisé auparavant.
    @{ Name='jarvis';         Port=8000;  Exe=$py;   Args=@('src\jarvis_api_minimal.py'); Cwd=$base },
    @{ Name='gateway';        Port=5001;  Exe=$py;   Args=@('-m','uvicorn','espria_system:app','--host','127.0.0.1','--port','5001'); Cwd=$base },
    @{ Name='cloud-desktop';  Port=5002;  Exe=$py;   Args=@('src\cloud_desktop_agent.py'); Cwd=$base },
    @{ Name='dashboard-node'; Port=5100;  Exe=$node; Args=@('api\server.mjs'); Cwd=$root },
    @{ Name='integrations';   Port=5102;  Exe=$py;   Args=@('src\integrations_adapter.py'); Cwd=$base },
    @{ Name='kanban';         Port=5103;  Exe=$py;   Args=@('src\veritas_kanban.py'); Cwd=$base },
    @{ Name='homedock';       Port=5104;  Exe=$py;   Args=@('src\homedock_dashboard.py'); Cwd=$base },
    # J159 — voix locale du HUD : WAV Supertonic en loopback, sans clé ni cloud.
    @{ Name='atulya-voice';   Port=5105;  Exe=$py;   Args=@('src\atulya_voice.py'); Cwd=$base },
    # :11435 et :31415 restent malgré le doublon apparent : dépendances réelles
    # (agent_mesh/self_improve/colibri_launcher et espria_system FREELLMAPI_BASE).
    @{ Name='ai-router';      Port=11435; Exe=$py;   Args=@('src\ai_router.py'); Cwd=$base },
    @{ Name='orchestrator';   Port=11436; Exe=$py;   Args=@('src\orchestrator.py'); Cwd=$base },
    @{ Name='agent-mesh';     Port=11437; Exe=$py;   Args=@('src\agent_mesh.py'); Cwd=$base },
    # Demarrage manuel uniquement : l'ancien lancement automatique échouait chaque minute
    # (ArgumentList vide) et interrompait toute la tournée de superviseur.
    @{ Name='freellmapi';     Port=31415; Exe='C:\Users\aether\Downloads\FreeLLMAPI-0.16.37-win\FreeLLMAPI.exe'; Args=@(); Cwd='C:\Users\aether\Downloads\FreeLLMAPI-0.16.37-win' },
    @{ Name='local-brain';    Port=31416; Exe=$py;   Args=@('-m','src.local_brain'); Cwd=$base; Env=@{ LOCAL_BRAIN_QUEUE_TIMEOUT="$queueTimeout" } },
    @{ Name='atulya';         Port=8501;  Exe=$py;   Args=@('-m','atulya.cli','serve'); Cwd=$root; Env=@{
        PYTHONPATH=$vendor;
        ATULYA_DATA_DIR=(Join-Path $base 'state\atulya');
        ATULYA_MODEL_PROVIDER='openai-compatible';
        ATULYA_MODEL_NAME='openset-llm';
        ATULYA_MODEL_BASE_URL='http://127.0.0.1:8080/v1';
        ATULYA_MODEL_TIMEOUT="$localTimeout";
        ATULYA_TURN_TIMEOUT="$turnTimeout";
        ATULYA_ATTEMPT_TIMEOUT="$attemptTimeout";
        ATULYA_LOCAL_MAX_TOKENS='24';
        # D23 : routeur EsprieAether (décision) puis FreeLLMAPI (modèles), GGUF local en repli.
        ATULYA_AETHER_ROUTER='1';
        ATULYA_AETHER_ROUTER_MODEL='aether-auto';
        ATULYA_AETHER_ROUTER_BASE_URL='http://127.0.0.1:11435/v1';
        ATULYA_FREELLM_PRIMARY='1';
        ATULYA_FREELLM_BASE_URL='http://127.0.0.1:31415/v1';
        ATULYA_FREELLM_MODEL='auto';
        ATULYA_FREELLM_KEY_FILE=(Join-Path $base 'state\freellmapi.key');
        ESPRIE_LOCAL_TIMEOUT="$localTimeout";
        ATULYA_FORCE_DARIJA='1';
        ATULYA_LANDING_URL='http://127.0.0.1:3860/jarvis.html';
        HF_HUB_DISABLE_SYMLINKS_WARNING='1'
    } },
    @{ Name='sentinel';       Port=8766;  Exe=$py;   Args=@('scripts\local_sentinel.py'); Cwd=$base; Env=@{ ESPRIE_SENTINEL_PORT='8766' } },
    @{ Name='g0dm0d3-ui';     Port=3860;  Exe=$node; Args=@('scripts\serve_g0dm0d3.mjs'); Cwd=$base },
    @{ Name='g0dm0d3-api';    Port=7860;  Exe=$node; Args=@('node_modules\tsx\dist\cli.mjs','api\server.ts'); Cwd=(Join-Path $base 'G0DM0D3'); Env=@{ PORT='7860'; G0DM0D3_API_HOST='127.0.0.1' } },
    # J202 — serveur ADB locale : aucun appareil n'est commandé, seul le daemon est relancé s'il tombe.
    @{ Name='adb-server';     Port=5038;  Exe=$adb;  Args=@('start-server'); Cwd=(Split-Path $adb); Env=@{ ANDROID_ADB_SERVER_PORT='5038' } }
)

$httpChecks = @{
    5000 = '/'
    8000 = '/health'
    5100 = '/'
    5105 = '/health'
    8501 = '/api/health'
    8766 = '/health'
    3860 = '/v1/health'
    7860 = '/v1/health'
}

function Invoke-Pass {
    $up = 0; $down = 0; $fixed = 0
    foreach ($svc in $services) {
        if (-not (Test-Port $svc.Port)) {
            $down++
            if ($svc.ContainsKey('SkipStart') -and $svc.SkipStart) {
                Log ("SKIP {0} (:{1}) demarrage manuel requis" -f $svc.Name, $svc.Port)
                continue
            }
            if (Start-Tracked $svc) { $fixed++ }
            continue
        }
        if ($httpChecks.ContainsKey($svc.Port)) {
            if (-not (Test-Http $svc.Port $httpChecks[$svc.Port])) {
                $down++; Log ("UNHEALTHY {0} (:{1})" -f $svc.Name, $svc.Port)
                Stop-PortOwner $svc.Port
                if (Start-Tracked $svc) { $fixed++ }
                continue
            }
        }
        $up++
    }

    $daemon = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*robot_daemon.py*' }
    if (-not $daemon) {
        if (Start-Tracked @{ Name='robot-daemon'; Port=0; Exe=$py; Args=@('robot_daemon.py','--interval','60'); Cwd=$base }) { $fixed++ }
    }

    # J158 — veilleuse GSM : scan ADB lecture seule UNIQUEMENT si la preuve est
    # absente ou périmée. Aucun SMS, appel, APK ou commande vers le lanceur USB.
    $gsmWatch = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*gsm_watcher.py*' }
    if (-not $gsmWatch) {
        if (Start-Tracked @{ Name='gsm-watcher'; Port=0; Exe=$py; Args=@('src\gsm_watcher.py','--daemon'); Cwd=$base; Env=@{ PYTHONIOENCODING='utf-8' } }) { $fixed++ }
    }

    # J152 — développement automatique : un seul cycle toutes les 5 minutes.
    # Le garde-fou (tests verts + chemins protégés) vit dans src/auto_dev.py.
    # Le venv Python de cette machine crée un processus intermédiaire + un enfant
    # avec la même ligne de commande : ne PAS traiter le second comme un doublon.
    $evolve = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*autonome_evolve.py*--daemon*' }
    if (-not $evolve) {
        if (Start-Tracked @{ Name='auto-evolve'; Port=0; Exe=$py; Args=@('src\autonome_evolve.py','--daemon'); Cwd=$base; Env=@{ SUNNAVOK_AUTO_COMMIT_PUSH='1'; PYTHONIOENCODING='utf-8' } }) { $fixed++ }
    }

    if ($legacyVoice) {
        $voice = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
            Where-Object { $_.CommandLine -like '*voice_daemon.py*' }
        if (-not $voice) {
            if (Start-Tracked @{ Name='voice-daemon'; Port=0; Exe=$py; Args=@('voice_daemon.py'); Cwd=$base }) { $fixed++ }
        }
        $voiceState = $(if ($voice) { 'ok' } else { 'started' })
    } else {
        # Un daemon hérité encore vivant produirait un second answer audible : on l'arrête.
        $legacy = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
            Where-Object { $_.CommandLine -like "*$base*voice_daemon.py*" }
        foreach ($proc in $legacy) { Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue }
        $voiceState = 'atulya-only'
    }

    Log ("PASS up={0} down={1} restarted={2} robots={3} voice={4} evolve={5}" -f $up, $down, $fixed, $(if ($daemon) { 'ok' } else { 'started' }), $voiceState, $(if ($evolve) { 'ok' } else { 'started' }))
}

Log 'SUPERVISOR start (24/7, loopback only, no secrets)'
Invoke-Pass
if ($Once) { Log 'SUPERVISOR once-mode done'; exit 0 }

while ($true) {
    Start-Sleep -Seconds $interval
    try { Invoke-Pass } catch { Log ("ERROR in pass: {0}" -f $_.Exception.Message) }
}
