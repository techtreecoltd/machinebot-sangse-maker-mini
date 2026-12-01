"""Tests for codex-image.ps1 that make no images.

They run the script with Windows PowerShell and a fake Codex, on a PATH without Git (only the
Windows folders and the WindowsApps folder that holds the WSL bash launcher). Nothing here calls bash.
Run: python -m unittest discover -s validation -p "test_codex_image.py"
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = next(ROOT.glob("plugins/*/skills/*/scripts/codex-image.ps1"))
SYSTEM_ROOT = os.environ.get("SystemRoot", r"C:\Windows")
POWERSHELL = Path(SYSTEM_ROOT) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
WINDOWS_APPS = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps"

FAKE_PS1 = r"""
$log = $env:FAKE_CODEX_LOG
$mode = $env:FAKE_CODEX_MODE
if ($args.Count -ge 2 -and $args[0] -eq 'login' -and $args[1] -eq 'status') {
  Add-Content -LiteralPath (Join-Path $log 'calls.txt') -Value 'login'
  if ($mode -eq 'nologin') { [Console]::Error.WriteLine('Not logged in'); exit 1 }
  if ($mode -eq 'apikey') { [Console]::Error.WriteLine('Logged in using an API key - sk-test'); exit 0 }
  [Console]::Error.WriteLine('Logged in using ChatGPT'); exit 0
}
if ($args.Count -ge 1 -and $args[0] -eq 'exec') {
  Add-Content -LiteralPath (Join-Path $log 'calls.txt') -Value 'exec'
  $ms = New-Object System.IO.MemoryStream
  [Console]::OpenStandardInput().CopyTo($ms)
  $utf8 = New-Object System.Text.UTF8Encoding $false
  [System.IO.File]::WriteAllText((Join-Path $log 'stdin.txt'), [System.Text.Encoding]::UTF8.GetString($ms.ToArray()), $utf8)
  [System.IO.File]::WriteAllLines((Join-Path $log 'args.txt'), [string[]]$args, $utf8)
  Write-Output '{"type":"thread.started","thread_id":"fake-thread-1"}'
  if ($mode -eq 'limit') {
    Write-Output '{"type":"turn.failed","error":{"message":"You have hit your usage limit. Try again later."}}'
    exit 1
  }
  $dir = Join-Path $env:CODEX_HOME 'generated_images\fake-thread-1'
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  [System.IO.File]::WriteAllBytes((Join-Path $dir 'exec-1.png'), [byte[]](137, 80, 78, 71, 13, 10, 26, 10, 1, 2, 3))
  Write-Output '{"type":"item.completed","item":{"id":"item_0","type":"agent_message","text":"DONE"}}'
  exit 0
}
exit 2
"""

FAKE_CMD = '@"{ps}" -NoProfile -ExecutionPolicy Bypass -File "%~dp0fake.ps1" %*\r\n@exit /b %ERRORLEVEL%\r\n'


@unittest.skipUnless(sys.platform == "win32", "codex-image.ps1 is the Windows path")
class CodexImageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)
        self.log = self.dir / "log"
        self.log.mkdir()
        self.home = self.dir / "codex-home"
        self.home.mkdir()
        self.fake = self.dir / "fake"
        self.fake.mkdir()
        (self.fake / "fake.ps1").write_text(FAKE_PS1, encoding="utf-8")
        (self.fake / "fake.cmd").write_text(FAKE_CMD.format(ps=POWERSHELL), encoding="ascii")
        self.prompt = self.dir / "prompt.txt"
        self.prompt.write_text("검은 텀블러 썸네일, 흰 배경", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_script(self, *args, mode="ok", fake=True, extra_path=(), app_package="NoSuch.CodexForTest"):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CODEX_", "MACHINEBOT_"))}
        env["PATH"] = os.pathsep.join([str(Path(SYSTEM_ROOT) / "System32"), SYSTEM_ROOT,
                                       str(POWERSHELL.parent), str(WINDOWS_APPS), *map(str, extra_path)])
        env["CODEX_HOME"] = str(self.home)
        env["FAKE_CODEX_LOG"] = str(self.log)
        env["FAKE_CODEX_MODE"] = mode
        if app_package:
            env["MACHINEBOT_CODEX_APP_PACKAGE"] = app_package
        if fake:
            env["MACHINEBOT_CODEX"] = str(self.fake / "fake.cmd")
        result = subprocess.run([str(POWERSHELL), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
                                env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        return result.returncode, result.stdout.strip()

    def calls(self):
        path = self.log / "calls.txt"
        return path.read_text(encoding="utf-8").split() if path.exists() else []

    def test_script_and_tests_do_not_call_bash(self):
        self.assertNotIn("bash", SCRIPT.read_text(encoding="ascii").lower())
        self.assertNotIn("bash", FAKE_PS1.lower() + FAKE_CMD.lower())

    def test_missing_prompt_file_is_bad_input(self):
        code, out = self.run_script("-PromptFile", str(self.dir / "none.txt"), "-Out", str(self.dir / "o.png"))
        self.assertEqual((1, True), (code, out.startswith("ERROR BAD_INPUT")), out)
        self.assertEqual([], self.calls())

    def test_missing_reference_is_bad_input(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), "-Image", str(self.dir / "none.jpg"))
        self.assertTrue(out.startswith("ERROR BAD_INPUT"), out)

    def test_bad_aspect_is_bad_input(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), "-Aspect", "wide")
        self.assertTrue(out.startswith("ERROR BAD_INPUT"), out)

    def test_no_codex_on_a_path_without_git(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), fake=False)
        self.assertEqual((1, True), (code, out.startswith("ERROR NO_CODEX")), out)
        code, out = self.run_script("-WhichCodex", fake=False)
        self.assertTrue(out.startswith("ERROR NO_CODEX"), out)

    def make_npm(self):
        npm = self.dir / "npm"
        js = npm / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
        js.parent.mkdir(parents=True)
        js.write_text("// fake", encoding="ascii")
        (npm / "codex.cmd").write_text("@exit /b 9\r\n", encoding="ascii")
        (npm / "node.exe").write_bytes(b"")
        return npm

    def test_lookup_explicit_path_first(self):
        code, out = self.run_script("-WhichCodex", extra_path=[self.make_npm()])
        self.assertEqual("CODEX " + str(self.fake / "fake.cmd"), out)

    def test_lookup_npm_package_runs_node_directly(self):
        npm = self.make_npm()
        code, out = self.run_script("-WhichCodex", fake=False, extra_path=[npm])
        self.assertEqual("CODEX {} {}".format(npm / "node.exe", npm / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"), out)

    def test_lookup_desktop_app_before_npm(self):
        probe = subprocess.run([str(POWERSHELL), "-NoProfile", "-Command", "(Get-AppxPackage -Name OpenAI.Codex) -ne $null"],
                               capture_output=True, text=True)
        if probe.stdout.strip() != "True":
            self.skipTest("Codex desktop app is not installed on this PC")
        code, out = self.run_script("-WhichCodex", fake=False, extra_path=[self.make_npm()], app_package=None)
        self.assertTrue(out.startswith("CODEX ") and out.endswith(r"app\resources\codex.exe"), out)

    def test_not_logged_in_stops_before_exec(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), mode="nologin")
        self.assertEqual((1, True), (code, out.startswith("ERROR NOT_LOGGED_IN")), out)
        self.assertEqual(["login"], self.calls())

    def test_api_key_login_stops_before_exec(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), mode="apikey")
        self.assertTrue(out.startswith("ERROR NOT_CHATGPT"), out)
        self.assertEqual(["login"], self.calls())

    def test_usage_limit(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), mode="limit")
        self.assertTrue(out.startswith("ERROR LIMIT"), out)
        self.assertFalse((self.dir / "o.png").exists())

    def test_image_is_copied_and_inputs_reach_codex(self):
        refs = [self.dir / "front.jpg", self.dir / "side.png"]
        for ref in refs:
            ref.write_bytes(b"x")
        out_png = self.dir / "work" / "01-thumbnail.png"
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(out_png),
                                    "-Image", "{},{}".format(*refs), "-Aspect", "2:3")
        self.assertEqual((0, "OK " + str(out_png)), (code, out))
        self.assertEqual((self.home / "generated_images" / "fake-thread-1" / "exec-1.png").read_bytes(), out_png.read_bytes())
        args = (self.log / "args.txt").read_text(encoding="utf-8").splitlines()
        stdin = (self.log / "stdin.txt").read_text(encoding="utf-8")
        self.assertIn("검은 텀블러 썸네일, 흰 배경", stdin)
        self.assertIn("Aspect ratio (width:height): 2:3", stdin)
        images = [args[i + 1] for i, a in enumerate(args) if a == "-i"]
        self.assertEqual([str(r) for r in refs], images)
        for flag in ("--ephemeral", "--ignore-user-config", "read-only", "shell_tool", "plugins", "--json"):
            self.assertIn(flag, args)


if __name__ == "__main__":
    unittest.main()

