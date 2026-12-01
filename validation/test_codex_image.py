"""Tests for codex-image.ps1 that make no images.

They run the script with Windows PowerShell against a fake Codex: a small console program compiled for the test
(so arguments reach a real .exe the way they reach codex.exe). The PATH has no Git and no node, only the Windows
folders and the WindowsApps folder that holds the WSL bash launcher. Nothing here calls bash.
Run: python -m unittest discover -s validation -p "test_codex_image.py"
"""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = next(ROOT.glob("plugins/*/skills/*/scripts/codex-image.ps1"))
SYSTEM_ROOT = os.environ.get("SystemRoot", r"C:\Windows")
POWERSHELL = Path(SYSTEM_ROOT) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
WINDOWS_APPS = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps"

FAKE_CS = r"""
using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Threading;

public static class FakeCodex {
  static string Log(string name) { return Path.Combine(Environment.GetEnvironmentVariable("FAKE_CODEX_LOG"), name); }
  static void Say(Stream o, string s) { byte[] b = Encoding.UTF8.GetBytes(s + "\n"); o.Write(b, 0, b.Length); o.Flush(); }
  public static int Main(string[] args) {
    string mode = Environment.GetEnvironmentVariable("FAKE_CODEX_MODE") ?? "ok";
    UTF8Encoding utf8 = new UTF8Encoding(false);
    Stream o = Console.OpenStandardOutput();
    if (args.Length >= 1 && args[0] == "child-sleep") { Thread.Sleep(600000); return 0; }
    if (args.Length >= 2 && args[0] == "login" && args[1] == "status") {
      File.AppendAllText(Log("calls.txt"), "login\n");
      if (mode == "loginhang") { Thread.Sleep(600000); return 0; }
      if (mode == "nologin") { Console.Error.WriteLine("Not logged in"); return 1; }
      if (mode == "apikey") { Console.Error.WriteLine("Logged in using an API key - sk-test"); return 0; }
      Console.Error.WriteLine("Logged in using ChatGPT");
      return 0;
    }
    if (args.Length >= 1 && args[0] == "exec") {
      File.AppendAllText(Log("calls.txt"), "exec\n");
      MemoryStream ms = new MemoryStream();
      Console.OpenStandardInput().CopyTo(ms);
      File.WriteAllText(Log("stdin.txt"), utf8.GetString(ms.ToArray()), utf8);
      File.WriteAllLines(Log("args.txt"), args, utf8);
      Say(o, "{\"type\":\"thread.started\",\"thread_id\":\"fake-thread-1\"}");
      if (mode == "hang") {
        Process child = Process.Start(new ProcessStartInfo(Process.GetCurrentProcess().MainModule.FileName, "child-sleep") { UseShellExecute = false });
        File.WriteAllText(Log("pids.txt"), Process.GetCurrentProcess().Id + " " + child.Id);
        Thread.Sleep(600000);
        return 0;
      }
      if (mode == "limit") { Say(o, "{\"type\":\"turn.failed\",\"error\":{\"message\":\"You have hit your usage limit. Try again later.\"}}"); return 1; }
      if (mode == "unauth") { Say(o, "{\"type\":\"turn.failed\",\"error\":{\"message\":\"unexpected status 401 Unauthorized: Missing bearer\"}}"); return 1; }
      if (mode != "noimage") {
        string dir = Path.Combine(Environment.GetEnvironmentVariable("CODEX_HOME"), "generated_images", "fake-thread-1");
        Directory.CreateDirectory(dir);
        File.WriteAllBytes(Path.Combine(dir, "exec-1.png"), new byte[] { 137, 80, 78, 71, 13, 10, 26, 10, 1, 2, 3 });
      }
      Say(o, "{\"type\":\"item.completed\",\"item\":{\"id\":\"item_0\",\"type\":\"agent_message\",\"text\":\"DONE\"}}");
      return 0;
    }
    return 2;
  }
}
"""


def alive(pid):
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    code = ctypes.c_ulong()
    kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    kernel32.CloseHandle(handle)
    return code.value == 259  # STILL_ACTIVE


@unittest.skipUnless(sys.platform == "win32", "codex-image.ps1 is the Windows path")
class CodexImageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tempfile.TemporaryDirectory()
        cls.fake_exe = Path(cls.build.name) / "fake" / "codex.exe"
        cls.fake_exe.parent.mkdir()
        source = Path(cls.build.name) / "fake.cs"
        source.write_text(FAKE_CS, encoding="utf-8")
        subprocess.run([str(POWERSHELL), "-NoProfile", "-Command",
                        "Add-Type -TypeDefinition ([IO.File]::ReadAllText($env:FAKE_SRC)) -OutputAssembly $env:FAKE_EXE -OutputType ConsoleApplication"],
                       env={**os.environ, "FAKE_SRC": str(source), "FAKE_EXE": str(cls.fake_exe)}, check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.build.cleanup()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)
        self.log = self.dir / "log"
        self.log.mkdir()
        self.home = self.dir / "codex-home"
        self.home.mkdir()
        self.prompt = self.dir / "prompt.txt"
        self.prompt.write_text("검은 텀블러 썸네일, 흰 배경", encoding="utf-8")

    def tearDown(self):
        for _ in range(20):
            try:
                self.temp.cleanup()
                return
            except PermissionError:
                time.sleep(0.5)

    def run_script(self, *args, mode="ok", codex="fake", extra_path=(), app_package="NoSuch.CodexForTest"):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CODEX_", "MACHINEBOT_"))}
        env["PATH"] = os.pathsep.join([str(Path(SYSTEM_ROOT) / "System32"), SYSTEM_ROOT,
                                       str(POWERSHELL.parent), str(WINDOWS_APPS), *map(str, extra_path)])
        env["CODEX_HOME"] = str(self.home)
        env["FAKE_CODEX_LOG"] = str(self.log)
        env["FAKE_CODEX_MODE"] = mode
        if app_package:
            env["MACHINEBOT_CODEX_APP_PACKAGE"] = app_package
        if codex == "fake":
            env["MACHINEBOT_CODEX"] = str(self.fake_exe)
        elif codex:
            env["MACHINEBOT_CODEX"] = str(codex)
        started = time.monotonic()
        result = subprocess.run([str(POWERSHELL), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args],
                                env=env, capture_output=True, timeout=120)
        self.elapsed = time.monotonic() - started
        return result.returncode, result.stdout.decode("utf-8").strip()

    def calls(self):
        path = self.log / "calls.txt"
        return path.read_text(encoding="utf-8").split() if path.exists() else []

    def make_npm(self):
        npm = self.dir / "npm"
        js = npm / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
        js.parent.mkdir(parents=True)
        js.write_text("// fake", encoding="ascii")
        (npm / "codex.cmd").write_text("@exit /b 9\r\n", encoding="ascii")
        (npm / "node.exe").write_bytes(b"")
        return npm

    def make_foreign_codex(self):
        shim = self.dir / "shim"
        shim.mkdir()
        shutil.copy(self.fake_exe, shim / "codex.exe")
        return shim

    def draw(self, mode="ok", **kw):
        return self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), mode=mode, **kw)

    def test_script_and_tests_do_not_call_bash(self):
        self.assertNotIn("bash", SCRIPT.read_text(encoding="ascii").lower())
        self.assertNotIn("bash", FAKE_CS.lower())

    # input checks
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

    # Codex lookup
    def test_no_codex_on_a_path_without_git(self):
        code, out = self.draw(codex=None)
        self.assertEqual((1, True), (code, out.startswith("ERROR NO_CODEX")), out)
        code, out = self.run_script("-WhichCodex", codex=None)
        self.assertTrue(out.startswith("ERROR NO_CODEX"), out)

    def test_explicit_codex_must_be_an_exe(self):
        cmd = self.dir / "codex.cmd"
        cmd.write_text("@exit /b 0\r\n", encoding="ascii")
        for target in (cmd, self.dir / "missing.exe"):
            code, out = self.run_script("-WhichCodex", codex=target)
            self.assertTrue(out.startswith("ERROR BAD_INPUT"), out)
        code, out = self.run_script("-WhichCodex", extra_path=[self.make_npm()])
        self.assertEqual("CODEX " + str(self.fake_exe), out)

    def test_npm_package_runs_node_directly(self):
        npm = self.make_npm()
        code, out = self.run_script("-WhichCodex", codex=None, extra_path=[npm])
        self.assertEqual("CODEX {} {}".format(npm / "node.exe", npm / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"), out)

    def test_other_codex_exe_on_path_is_never_used(self):
        shim, npm = self.make_foreign_codex(), self.make_npm()
        code, out = self.run_script("-WhichCodex", codex=None, extra_path=[shim, npm])
        self.assertEqual("CODEX {} {}".format(npm / "node.exe", npm / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"), out)
        code, out = self.run_script("-WhichCodex", codex=None, extra_path=[shim])
        self.assertTrue(out.startswith("ERROR NO_CODEX"), out)
        code, out = self.draw(codex=None, extra_path=[shim])
        self.assertTrue(out.startswith("ERROR NO_CODEX"), out)
        self.assertEqual([], self.calls())

    def test_desktop_app_before_npm(self):
        probe = subprocess.run([str(POWERSHELL), "-NoProfile", "-Command", "(Get-AppxPackage -Name OpenAI.Codex) -ne $null"],
                               capture_output=True, text=True)
        if probe.stdout.strip() != "True":
            self.skipTest("Codex desktop app is not installed on this PC")
        code, out = self.run_script("-WhichCodex", codex=None, extra_path=[self.make_npm()], app_package=None)
        self.assertTrue(out.startswith("CODEX ") and out.endswith(r"app\resources\codex.exe"), out)

    # sign-in and result classification
    def test_not_logged_in_stops_before_exec(self):
        code, out = self.draw("nologin")
        self.assertEqual((1, True), (code, out.startswith("ERROR NOT_LOGGED_IN")), out)
        self.assertEqual(["login"], self.calls())

    def test_api_key_login_stops_before_exec(self):
        code, out = self.draw("apikey")
        self.assertTrue(out.startswith("ERROR NOT_CHATGPT"), out)
        self.assertEqual(["login"], self.calls())

    def test_sign_in_check_that_never_ends_is_failed(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), "-TimeoutSec", "2", mode="loginhang")
        self.assertTrue(out.startswith("ERROR FAILED") and "sign-in check" in out, out)
        self.assertLess(self.elapsed, 30)

    def test_usage_limit(self):
        code, out = self.draw("limit")
        self.assertTrue(out.startswith("ERROR LIMIT"), out)
        self.assertFalse((self.dir / "o.png").exists())

    def test_401_is_not_logged_in(self):
        code, out = self.draw("unauth")
        self.assertTrue(out.startswith("ERROR NOT_LOGGED_IN"), out)

    def test_finishing_without_an_image_is_failed(self):
        old = self.dir / "o.png"
        old.write_bytes(b"old")
        code, out = self.draw("noimage")
        self.assertTrue(out.startswith("ERROR FAILED"), out)
        self.assertEqual(b"old", old.read_bytes())

    def test_timeout_stops_the_whole_codex_tree(self):
        code, out = self.run_script("-PromptFile", str(self.prompt), "-Out", str(self.dir / "o.png"), "-TimeoutSec", "3", mode="hang")
        self.assertEqual((1, True), (code, out.startswith("ERROR TIMEOUT")), out)
        self.assertLess(self.elapsed, 30)
        pids = [int(p) for p in (self.log / "pids.txt").read_text().split()]
        time.sleep(1)
        self.assertEqual([], [p for p in pids if alive(p)])

    def test_default_limits_fit_a_five_minute_host_limit(self):
        text = SCRIPT.read_text(encoding="ascii")
        self.assertIn("[int]$TimeoutSec = 240", text)
        self.assertIn("[Math]::Min(30, $TimeoutSec)", text)

    # success path
    def test_image_is_copied_and_inputs_reach_codex(self):
        work = self.dir / "작업 폴더 1"
        work.mkdir()
        prompt = work / "프롬프트 01.txt"
        prompt.write_text("검은 텀블러 썸네일, 흰 배경", encoding="utf-8")
        refs = [work / "정면 사진.jpg", work / "side,2.jpg"]
        for ref in refs:
            ref.write_bytes(b"x")
        out_png = work / "결과 폴더" / "01 썸네일.png"
        code, out = self.run_script("-PromptFile", str(prompt), "-Out", str(out_png),
                                    "-Image", "|".join(map(str, refs)), "-Aspect", "2:3")
        self.assertEqual((0, "OK " + str(out_png)), (code, out))
        self.assertEqual((self.home / "generated_images" / "fake-thread-1" / "exec-1.png").read_bytes(), out_png.read_bytes())
        args = (self.log / "args.txt").read_text(encoding="utf-8").splitlines()
        stdin = (self.log / "stdin.txt").read_text(encoding="utf-8")
        self.assertIn("검은 텀블러 썸네일, 흰 배경", stdin)
        self.assertIn("Aspect ratio (width:height): 2:3", stdin)
        self.assertEqual([str(r) for r in refs], [args[i + 1] for i, a in enumerate(args) if a == "-i"])
        for flag in ("--ephemeral", "--ignore-user-config", "read-only", "shell_tool", "plugins", "--json"):
            self.assertIn(flag, args)
        self.assertEqual(1, sum(a.startswith("developer_instructions=") for a in args))


if __name__ == "__main__":
    unittest.main()

