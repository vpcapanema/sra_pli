#!/usr/bin/env pwsh
param(
    [Parameter(Mandatory = $true)]
    [string] $Message,
    [switch] $SkipDeploy,
    [string] $SshHost = 'concremat-aws',
    [string] $VmPath = '/opt/sra-pli'
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location (Split-Path $PSScriptRoot -Parent)
$branch = git branch --show-current
if ($branch -ne 'main') { throw 'A publicacao usa a branch main.' }
if ($VmPath -notmatch '^/[a-zA-Z0-9_/-]+$') { throw 'Diretorio da VM invalido.' }
if (-not $Message.Trim()) { throw 'Informe a mensagem do commit.' }

git fetch origin main
$null = git merge-base --is-ancestor origin/main HEAD
$changes = @(git status --porcelain --untracked-files=all -- . ':!desktop.ini' ':!docs/credenciais_render.txt' ':!env_vars_update.json')
if ($changes.Count) {
    git add -A -- . ':!desktop.ini' ':!docs/credenciais_render.txt' ':!env_vars_update.json'
    $staged = @(git diff --cached --name-only)
    if ($staged -match '(^|/)(\.env(?!\.example$)|credenciais_render\.txt|env_vars_update\.json|desktop\.ini)') {
        throw 'O indice inclui arquivos locais ou de credenciais.'
    }
    git diff --cached --check
    git commit -m $Message
}
git push origin HEAD:main
$sha = git rev-parse HEAD
if (-not $SkipDeploy) {
    ssh -o BatchMode=yes -o ConnectTimeout=10 $SshHost "cd '$VmPath' && bash deploy/deploy-aws.sh '$sha'"
}
