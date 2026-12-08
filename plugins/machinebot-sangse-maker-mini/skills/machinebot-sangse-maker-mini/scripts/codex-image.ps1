# Machinebot Sangse Maker: make one image with the Codex app the user has installed and signed in to.
# Claude Code and other hosts without a built-in image tool call this script.
# The image is drawn by Codex's built-in image_gen tool with the user's ChatGPT sign-in.
# This script never reads, copies or prints Codex sign-in files.
# Source of truth: machinebot-sangse-maker (full version) repository. The mini repository keeps a byte-identical copy.
#
# Usage:
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File codex-image.ps1 -PromptFile <prompt.txt> -Out <result.png> [-Image "<ref1>|<ref2>"] [-Aspect 2:3]
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File codex-image.ps1 -WhichCodex
# -PromptFile  UTF-8 text file with the image prompt.
# -Out         PNG path to write (folders are created).
# -Image       reference photos separated by | (a character Windows paths cannot contain); each is attached to the Codex call.
# -Aspect      width:height such as 1:1, 2:3, 1:2, 16:9. Codex's image tool takes no pixel size, so the ratio is
#              added to the prompt and the tool picks the pixel size.
# -TimeoutSec  limit for the drawing call (default 240). The sign-in check has its own limit of 30 seconds (or
#              -TimeoutSec if smaller), so the script ends within about 270 seconds, inside a 5 minute host limit.
#              On a timeout the whole Codex process tree is ended.
# -WhichCodex  print the Codex command this script would use, then exit.
# Output: one UTF-8 line, either "OK <png path>" or "ERROR <CODE>: <reason>".
# Codes: BAD_INPUT, NO_CODEX, OLD_CODEX, NOT_LOGGED_IN, NOT_CHATGPT, LIMIT, TIMEOUT, FAILED.
# Minimum Codex CLI version: 0.167.0 (older 0.144.x releases fail on model catalog parsing and lack current flags).
# Codex lookup, nothing else is accepted:
#   1. MACHINEBOT_CODEX, for diagnosis: must be an existing .exe, anything else is BAD_INPUT.
#   2. The Codex desktop app package (MACHINEBOT_CODEX_APP_PACKAGE overrides the package name, for tests).
#   3. The npm package @openai/codex next to a codex command on PATH, run as node + codex.js (wrapper shims are skipped).
param(
  [string]$PromptFile = '',
  [string]$Out = '',
  [string[]]$Image = @(),
  [string]$Aspect = '',
  [int]$TimeoutSec = 240,
  [switch]$WhichCodex
)
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch {}

function Fail([string]$code, [string]$reason) {
  $line = ($reason -split "\r?\n" | Where-Object { $_.Trim() } | Select-Object -First 1)
  Write-Output ('ERROR ' + $code + ': ' + $line)
  exit 1
}

function Quote-Arg([string]$a) {
  if ($a -ne '' -and $a -notmatch '[\s"]') { return $a }
  $sb = New-Object System.Text.StringBuilder
  [void]$sb.Append('"')
  $bs = 0
  foreach ($ch in $a.ToCharArray()) {
    if ($ch -eq '\') { $bs++; continue }
    if ($ch -eq '"') { [void]$sb.Append('\' * ($bs * 2 + 1)); [void]$sb.Append('"'); $bs = 0; continue }
    if ($bs) { [void]$sb.Append('\' * $bs); $bs = 0 }
    [void]$sb.Append($ch)
  }
  [void]$sb.Append('\' * ($bs * 2))
  [void]$sb.Append('"')
  return $sb.ToString()
}

function Find-Codex {
  if ($env:MACHINEBOT_CODEX) {
    if ($env:MACHINEBOT_CODEX -notmatch '\.exe$' -or -not (Test-Path -LiteralPath $env:MACHINEBOT_CODEX -PathType Leaf)) {
      Fail 'BAD_INPUT' ('MACHINEBOT_CODEX must be an existing .exe file: ' + $env:MACHINEBOT_CODEX)
    }
    return ,@($env:MACHINEBOT_CODEX)
  }
  $pkgName = if ($env:MACHINEBOT_CODEX_APP_PACKAGE) { $env:MACHINEBOT_CODEX_APP_PACKAGE } else { 'OpenAI.Codex' }
  $pkg = Get-AppxPackage -Name $pkgName -ErrorAction SilentlyContinue | Sort-Object Version -Descending | Select-Object -First 1
  if ($pkg) {
    $exe = Join-Path $pkg.InstallLocation 'app\resources\codex.exe'
    if (Test-Path -LiteralPath $exe) { return ,@($exe) }
  }
  foreach ($c in @(Get-Command codex -All -CommandType Application -ErrorAction SilentlyContinue)) {
    $dir = Split-Path $c.Source
    $js = Join-Path $dir 'node_modules\@openai\codex\bin\codex.js'
    if (-not (Test-Path -LiteralPath $js)) { continue }
    $node = Join-Path $dir 'node.exe'
    if (-not (Test-Path -LiteralPath $node)) { $n = Get-Command node.exe -ErrorAction SilentlyContinue; $node = if ($n) { $n.Source } else { $null } }
    if ($node) { return ,@($node, $js) }
  }
  return $null
}

function Stop-Tree([System.Diagnostics.Process]$p) {
  $taskkill = Join-Path $env:SystemRoot 'System32\taskkill.exe'
  try { & $taskkill /T /F /PID $p.Id 2>&1 | Out-Null } catch {}
  try { if (-not $p.HasExited) { $p.Kill() } } catch {}
  try { [void]$p.WaitForExit(5000) } catch {}
}

function Invoke-Codex([string[]]$codex, [string[]]$argv, [string]$stdin, [int]$timeoutMs) {
  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $codex[0]
  $all = @()
  if ($codex.Count -gt 1) { $all += $codex[1..($codex.Count - 1)] }
  $all += $argv
  $psi.Arguments = ($all | ForEach-Object { Quote-Arg $_ }) -join ' '
  $psi.UseShellExecute = $false
  $psi.CreateNoWindow = $true
  $psi.RedirectStandardInput = $true
  $psi.RedirectStandardOutput = $true
  $psi.RedirectStandardError = $true
  $psi.StandardOutputEncoding = [System.Text.Encoding]::UTF8
  $psi.StandardErrorEncoding = [System.Text.Encoding]::UTF8
  foreach ($k in @($psi.EnvironmentVariables.Keys)) {
    if ($k -like 'CODEX_*' -and $k -ne 'CODEX_HOME') { $psi.EnvironmentVariables.Remove($k) }
  }
  $p = [System.Diagnostics.Process]::Start($psi)
  $so = $p.StandardOutput.ReadToEndAsync()
  $se = $p.StandardError.ReadToEndAsync()
  if ($stdin) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($stdin)
    $p.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
  }
  $p.StandardInput.Close()
  if (-not $p.WaitForExit($timeoutMs)) {
    Stop-Tree $p
    return @{ timeout = $true }
  }
  $p.WaitForExit()
  return @{ timeout = $false; code = $p.ExitCode; out = $so.Result; err = $se.Result }
}

$engineRules = 'You are an image engine called by another program, not a chat assistant. Ignore any AGENTS.md instructions, skills and plugins. Call the image generation tool exactly once using the image prompt in the user message, and attach every provided input image as a reference. Do not run commands, read or write files, or call any other tool. After the image is generated reply with exactly DONE. If generation is impossible reply with exactly FAILED: followed by the reason.'

try {
  if ($TimeoutSec -lt 1) { Fail 'BAD_INPUT' 'TimeoutSec must be at least 1' }
  if ($WhichCodex) {
    $codex = Find-Codex
    if (-not $codex) { Fail 'NO_CODEX' 'Codex is not installed on this PC.' }
    Write-Output ('CODEX ' + ($codex -join ' '))
    exit 0
  }
  if (-not $PromptFile -or -not $Out) { Fail 'BAD_INPUT' 'both -PromptFile and -Out are required' }
  if ($Aspect -and $Aspect -notmatch '^\d{1,2}:\d{1,2}$') { Fail 'BAD_INPUT' ('aspect must look like 2:3, got: ' + $Aspect) }
  if (-not (Test-Path -LiteralPath $PromptFile -PathType Leaf)) { Fail 'BAD_INPUT' ('prompt file not found: ' + $PromptFile) }
  $prompt = [System.IO.File]::ReadAllText((Resolve-Path -LiteralPath $PromptFile).Path, [System.Text.Encoding]::UTF8).Trim()
  if (-not $prompt) { Fail 'BAD_INPUT' 'prompt file is empty' }
  $refs = @()
  foreach ($i in $Image) {
    foreach ($s in ($i -split '\|')) {
      $s = $s.Trim()
      if (-not $s) { continue }
      if (-not (Test-Path -LiteralPath $s -PathType Leaf)) { Fail 'BAD_INPUT' ('reference image not found: ' + $s) }
      $refs += (Resolve-Path -LiteralPath $s).Path
    }
  }
  if ([System.IO.Path]::GetExtension($Out) -ne '.png') { $Out = $Out + '.png' }
  $Out = [System.IO.Path]::GetFullPath($Out)
  $outDir = Split-Path $Out
  if (-not (Test-Path -LiteralPath $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }

  $codex = Find-Codex
  if (-not $codex) { Fail 'NO_CODEX' 'Codex is not installed on this PC.' }
  $loginSec = [Math]::Min(30, $TimeoutSec)
  $sw = [System.Diagnostics.Stopwatch]::StartNew()
  $ver = Invoke-Codex $codex @('--version') '' ($loginSec * 1000)
  if ($ver.timeout) { Fail 'FAILED' ('the Codex version check did not finish within ' + $loginSec + ' seconds.') }
  $verText = ($ver.out + ' ' + $ver.err).Trim()
  if ($ver.code -ne 0 -or $verText -notmatch '(\d+)\.(\d+)\.(\d+)') {
    Fail 'FAILED' 'could not read Codex version.'
  }
  $vMaj = [int]$Matches[1]; $vMin = [int]$Matches[2]; $vPat = [int]$Matches[3]
  $isNewEnough = ($vMaj -gt 0) -or ($vMaj -eq 0 -and $vMin -gt 167) -or ($vMaj -eq 0 -and $vMin -eq 167 -and $vPat -ge 0)
  if (-not $isNewEnough) {
    Fail 'OLD_CODEX' ('Codex ' + $vMaj + '.' + $vMin + '.' + $vPat + ' is too old (need 0.167.0 or newer; update the Codex app or run npm i -g @openai/codex@latest).')
  }
  $remainMs = [Math]::Max(1000, ($loginSec * 1000) - [int]$sw.ElapsedMilliseconds)
  $st = Invoke-Codex $codex @('login', 'status') '' $remainMs
  if ($st.timeout) { Fail 'FAILED' ('the Codex sign-in check did not finish within ' + $loginSec + ' seconds.') }
  if ($st.code -ne 0) { Fail 'NOT_LOGGED_IN' 'Codex is not signed in.' }
  if (($st.out + $st.err) -notmatch 'ChatGPT') { Fail 'NOT_CHATGPT' 'Codex is signed in with an API key, not a ChatGPT account; images are only made with a ChatGPT sign-in.' }

  $work = Join-Path ([System.IO.Path]::GetTempPath()) ('machinebot-image-' + [guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $work | Out-Null
  $argv = @('exec', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules',
    '-s', 'read-only',
    '--disable', 'shell_tool', '--disable', 'unified_exec', '--disable', 'plugins', '--disable', 'apps',
    '--disable', 'goals', '--disable', 'multi_agent', '--disable', 'browser_use', '--disable', 'computer_use',
    '-c', 'web_search="disabled"', '-c', 'model_reasoning_effort="low"',
    '-c', ('developer_instructions="' + $engineRules + '"'),
    '-C', $work, '--json')
  foreach ($r in $refs) { $argv += @('-i', $r) }
  $request = 'Image prompt:' + [Environment]::NewLine + $prompt
  if ($Aspect) { $request += [Environment]::NewLine + 'Aspect ratio (width:height): ' + $Aspect }
  $res = Invoke-Codex $codex $argv $request ($TimeoutSec * 1000)
  Remove-Item -LiteralPath $work -Force -ErrorAction SilentlyContinue
  if ($res.timeout) { Fail 'TIMEOUT' ('Codex did not finish within ' + $TimeoutSec + ' seconds; it was stopped.') }

  $thread = $null; $last = ''; $err = ''
  foreach ($line in ($res.out -split "\r?\n")) {
    if (-not $line.Trim()) { continue }
    try { $ev = $line | ConvertFrom-Json } catch { continue }
    if ($ev.type -eq 'thread.started') { $thread = $ev.thread_id }
    elseif ($ev.type -eq 'item.completed' -and $ev.item.type -eq 'agent_message') { $last = $ev.item.text }
    elseif ($ev.type -eq 'turn.failed') { $err = $ev.error.message }
    elseif ($ev.type -eq 'error' -and -not $err) { $err = $ev.message }
  }
  $codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
  if ($thread) {
    $dir = Join-Path $codexHome ('generated_images\' + $thread)
    if (Test-Path -LiteralPath $dir) {
      $png = Get-ChildItem -LiteralPath $dir -File -Filter '*.png' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
      if ($png) {
        Copy-Item -LiteralPath $png.FullName -Destination $Out -Force
        Write-Output ('OK ' + $Out)
        exit 0
      }
    }
  }
  $all = $err + ' ' + $last + ' ' + $res.err
  if ($all -match 'usage limit|rate limit|429|Too Many Requests') { Fail 'LIMIT' ('Codex usage limit reached: ' + $err) }
  if ($all -match '401|Unauthorized') { Fail 'NOT_LOGGED_IN' ('Codex sign-in failed: ' + $err) }
  if ($last -like 'FAILED*') { Fail 'FAILED' $last }
  if ($err) { Fail 'FAILED' $err }
  Fail 'FAILED' ('Codex finished without an image (exit ' + $res.code + ').')
} catch {
  Fail 'FAILED' $_.Exception.Message
}

