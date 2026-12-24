"""The single-install lock of both installers: two runs exclude each other when they share a testlab root, a database
prefix or a folder they write, and run side by side when they share none. The lock functions are cut out of the
installers and run for real; no install is started."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")
BASH = shutil.which("bash")
if BASH and "system32" in BASH.lower():  # the WSL launcher, not a shell that reads these paths
    BASH = None


def function(name, script, opening):
    with open(os.path.join(HERE, script), encoding="utf-8") as handle:
        text = handle.read()
    match = re.search(r"^%s(?![\w-]).*?^}\n" % re.escape(opening % name), text, re.S | re.M)
    assert match, "%s lacks %s" % (script, name)
    return match.group(0)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mcm-lock-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.tag = "t1_locktest_%d_%s" % (os.getpid(), os.path.basename(self.tmp)[-6:].lower())

    def config(self, root, prefix, **more):
        folder = os.path.join(self.tmp, root).replace("\\", "/")
        values = {"root": folder, "server": folder + "/server", "build": folder + "/build",
                  "prefix": self.tag + "_" + prefix}
        for key, value in more.items():
            values[key] = os.path.join(self.tmp, value).replace("\\", "/")
        return values


@unittest.skipUnless(POWERSHELL and os.name == "nt", "needs Windows PowerShell")
class PowerShellLock(Base):
    def script(self, values, tail):
        names = ("Test-NamedMutexExists", "Get-InstallLockKeys", "Assert-SingleInstance", "Remove-PipelineSingleton")
        text = "$ErrorActionPreference = 'Stop'\n$script:SingletonMutexes = @()\n"
        text += "".join(function(name, "Install-Testlab.ps1", "function %s") for name in names)
        text += ("$p = '%(prefix)s'\n$ctx = [pscustomobject]@{ TestlabRoot = '%(root)s'; ServerDir = '%(server)s'; "
                 "BuildDir = '%(build)s'; NoBuild = $false; SourceRepoUrl = ''; SourceDir = ''; DbRepoUrl = ''; "
                 "DbRepoDir = ''; ExtractEnabled = $false; DataSource = ''; DataDir = ''; "
                 "DbNames = @($p, ($p + '_characters'), ($p + '_logon'), ($p + '_logs')) }\n" % values)
        text += ("try { Assert-SingleInstance -Keys (Get-InstallLockKeys -Context $ctx) } "
                 "catch { Write-Output ('REFUSED ' + $_.Exception.Message); exit 2 }\n" + tail)
        path = os.path.join(self.tmp, "lock%d.ps1" % len(os.listdir(self.tmp)))
        with open(path, "w", encoding="utf-8-sig") as handle:
            handle.write(text)
        return [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path]

    def attempt(self, values):
        done = subprocess.run(self.script(values, "Write-Output 'ACQUIRED'\n"), capture_output=True, text=True,
                              timeout=60)
        self.assertIn(done.returncode, (0, 2), done.stdout + done.stderr)
        return done.stdout

    def test_exclusion(self):
        held = self.config("a", "a")
        holder = subprocess.Popen(self.script(held, "Write-Output 'ACQUIRED'\n[void][Console]::In.ReadLine()\n"),
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual("ACQUIRED", holder.stdout.readline().strip())
            self.assertIn("ACQUIRED", self.attempt(self.config("b", "b")))
            self.assertRegex(self.attempt(self.config("a", "b", server="s2", build="b2")), "REFUSED .*folder")
            self.assertRegex(self.attempt(self.config("c", "a")), "REFUSED .*database")
            self.assertRegex(self.attempt(self.config("c", "A")), "REFUSED .*database")
            # a prefix that names a database of the other run
            self.assertRegex(self.attempt(self.config("c", "a_logs")), "REFUSED .*database")
            self.assertRegex(self.attempt(self.config("d", "d", server="a/server")), "REFUSED .*folder")
        finally:
            holder.communicate("\n", timeout=60)
        self.assertIn("ACQUIRED", self.attempt(held))


@unittest.skipUnless(BASH, "needs bash")
class ShellLock(Base):
    def script(self, values, body):
        text = "set -eu\n" + "".join(function(name, "setup-testlab.sh", "%s()")
                                     for name in ("install_lock_keys", "acquire_shared_locks", "close_lock_fds"))
        text += ("die() { echo \"$1\" >&2; exit 1; }\nSHARED_LOCK_FDS=()\nSHARED_LOCK_DIR=\"$(pwd)\"\nLOCK_FD=\n"
                 "CFG_TESTLAB_ROOT='%(root)s'\nCFG_SERVER_DIR='%(server)s'\nCFG_BUILD_DIR='%(build)s'\nNO_BUILD=0\n"
                 "CFG_SOURCE_URL=\nCFG_SOURCE_DIR=\nCFG_DB_URL=\nCFG_DB_DIR=\nCFG_EXTRACT_ENABLED=0\n"
                 "CFG_DATA_SOURCE=\nCFG_DATA_DIR=\n"
                 "p='%(prefix)s'\nDB_NAMES=(\"$p\" \"${p}_characters\" \"${p}_logon\" \"${p}_logs\")\n" % values)
        path = os.path.join(self.tmp, "lock%d.sh" % len(os.listdir(self.tmp)))
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + body)
        return [BASH, path.replace("\\", "/")]

    def keys(self, values):
        done = subprocess.run(self.script(values, "install_lock_keys\n"), capture_output=True, text=True, timeout=60)
        self.assertEqual(0, done.returncode, done.stderr)
        return set(done.stdout.splitlines())

    def test_keys(self):
        a = self.keys(self.config("a", "a"))
        self.assertFalse(a & self.keys(self.config("b", "b")))
        self.assertTrue(a & self.keys(self.config("a", "b", server="s2", build="b2")))
        self.assertTrue(a & self.keys(self.config("c", "a")))
        self.assertTrue(a & self.keys(self.config("c", "a_logs")))

    @unittest.skipUnless(shutil.which("flock") and os.name != "nt", "needs flock")
    def test_exclusion(self):
        hold = "acquire_shared_locks\necho ACQUIRED\nread -r _\n"
        holder = subprocess.Popen(self.script(self.config("a", "a"), hold), cwd=self.tmp, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True)

        def attempt(values):
            return subprocess.run(self.script(values, "acquire_shared_locks\n"), cwd=self.tmp, capture_output=True,
                                  text=True, timeout=60).returncode
        try:
            self.assertEqual("ACQUIRED", holder.stdout.readline().strip())
            self.assertEqual(0, attempt(self.config("b", "b")))
            self.assertEqual(2, attempt(self.config("c", "a")))
        finally:
            holder.communicate("\n", timeout=60)
        self.assertEqual(0, attempt(self.config("c", "a")))


if __name__ == "__main__":
    unittest.main()
