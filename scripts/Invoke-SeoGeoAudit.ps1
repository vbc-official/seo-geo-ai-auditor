<#
.SYNOPSIS
Runs Technical SEO and GEO (AI Search) audit, JSON-LD validation, and llms.txt generation.

.DESCRIPTION
Orchestrates seo_geo_audit.py, schema_validator.js, and llms_txt_generator.ts
against a local HTML file or live URL with zero external dependencies.

.PARAMETER Target
Path to a local HTML file or an http(s):// URL. Defaults to templates/sample-page.html.

.PARAMETER Json
Emit JSON output from the Python auditor and JS schema validator.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$Target,

    [switch]$Json
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

if (-not $Target) {
    $Target = Join-Path $RepoRoot 'templates\sample-page.html'
}

$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) {
    $PythonCmd = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $PythonCmd) {
    throw 'Python 3.12+ is required but was not found on PATH.'
}

$NodeCmd = Get-Command node -ErrorAction SilentlyContinue
if (-not $NodeCmd) {
    throw 'Node.js v26+ is required but was not found on PATH.'
}

Write-Host "==> Running SEO + GEO Audit on: $Target" -ForegroundColor Cyan
$AuditArgs = @((Join-Path $ScriptDir 'seo_geo_audit.py'), $Target)
if ($Json) { $AuditArgs += '--json' }
& $PythonCmd.Source @AuditArgs
if ($LASTEXITCODE -ne 0) {
    throw "seo_geo_audit.py exited with code $LASTEXITCODE"
}

Write-Host "`n==> Validating JSON-LD Schema.org blocks" -ForegroundColor Cyan
$SchemaArgs = @((Join-Path $ScriptDir 'schema_validator.js'), $Target)
if ($Json) { $SchemaArgs += '--json' }
& $NodeCmd.Source @SchemaArgs
if ($LASTEXITCODE -ne 0) {
    throw "schema_validator.js exited with code $LASTEXITCODE"
}

if (Test-Path -LiteralPath $Target) {
    Write-Host "`n==> Generating llms.txt and JSON-LD snippets" -ForegroundColor Cyan
    $GenArgs = @((Join-Path $ScriptDir 'llms_txt_generator.ts'), '--html', $Target)
    if ($Json) { $GenArgs += '--json' }
    & $NodeCmd.Source @GenArgs
    if ($LASTEXITCODE -ne 0) {
        throw "llms_txt_generator.ts exited with code $LASTEXITCODE"
    }
}
