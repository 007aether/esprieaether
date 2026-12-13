# EsprieAether — install.js (Ordre d'installation sur n'importe quel PC)
# Le repo est déjà sur GitHub (007aether/esprieaether). Ce script clone/met à jour
# le repo, installe les dépendances, et lance les services EsprieAether.
# Usage (Windows, PowerShell en Administrateur pour Docker Desktop si besoin):
#   git clone git@github.com:007aether/esprieaether.git ~/esprieaether
#   cd ~/esprieaether
#   .\install-node.ps1

Write-Host "=== EsprieAether Node Installer ===" -ForegroundColor Cyan

# 1) Vérifier les prérequis
$checks = @()
foreach ($cmd in @('git','python','node','docker')) {
    $p = Get-Command $cmd -ErrorAction SilentlyContinue
    $checks += "$cmd : $(if ($p) { $p.Source } else { 'MANQUANT' })"
}
$checks | ForEach-Object { Write-Host $_ }
Write-Host "Note: Docker Desktop doit être démarré (docker ps). Python 3.11+ requis."
Write-Host "Si un outil manque, installe-le puis relance ce script."

# 2) Mettre à jour le repo (clone déjà fait normalement)
if (Test-Path ".git") {
    Write-Host "`nMise à jour git pull..."
    git pull origin main
}

# 3) Environnement virtuel Python + dépendances
if (-not (Test-Path ".venv")) {
    Write-Host "`nCréation du venv..."
    python -m venv .venv
}
& ".\.venv\Scripts\Activate.ps1" -ErrorAction SilentlyContinue
if (Test-Path "requirements.txt") {
    Write-Host "Installation des dépendances Python..."
    & ".\.venv\Scripts\pip.exe" install -r requirements.txt
}

# 4) Copier .env.example si pas de .env
if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
    Copy-Item ".env.example" ".env" -Force
    Write-Host ".env créé depuis .env.example — édite les secrets dedans."
}

# 5) Docker (optionnel mais recommandé)
if (Get-Command docker -ErrorAction SilentlyContinue) {
    Write-Host "`nDémarrage des containers Docker (compose)..."
    if (Test-Path "docker-compose.local.yml") {
        docker compose -f docker-compose.local.yml up -d --build
    } elseif (Test-Path "docker-compose.yml") {
        docker compose up -d --build
    }
}

# 6) Lancement des services via AetherRun.ps1 (chemins adaptés dynamiquement)
Write-Host "`nLancement des services EsprieAether..."
if (Test-Path ".\AetherRun.ps1") {
    # AetherRun.ps1 contient des chemins codés en dur (C:\Users\ESPRIEAETHER\...)
    # On le lance donc seulement si ces chemins existent; sinon on lance les services principaux.
    $repoPaths = @("C:\Users\ESPRIEAETHER\Desktop\esprieaether", "$HOME\Desktop\esprieaether", "$PWD")
    $found = $repoPaths | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    if ($found -and (Test-Path "$found\AetherRun.ps1")) {
        & "$found\AetherRun.ps1"
    } else {
        Write-Host "AetherRun.ps1 non trouvé aux chemins attendus — lance manuellement:"
        Write-Host "  python src\ai_router.py      (port 11435)"
        Write-Host "  python src\web_interface.py (port 5000)"
        Write-Host "  python src\sunna_api.py     (port 5100)"
    }
} else {
    Write-Host "Services de base:"
    Write-Host "  python src\ai_router.py      (port 11435)"
    Write-Host "  python src\web_interface.py (port 5000)"
    Write-Host "  python src\sunna_api.py     (port 5100)"
}

Write-Host "`n=== Installation terminée ===" -ForegroundColor Green
Write-Host "Vérifie: docker ps ; curl http://127.0.0.1:5000/health"