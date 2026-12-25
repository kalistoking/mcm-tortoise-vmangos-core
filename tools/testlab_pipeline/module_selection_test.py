"""The module selection of both installers, run for real against this source tree's modules/.

One build serves a rows and a cpp install (-NoBuild / --no-build): mangosd refuses to start without the config of any
module it was built with, so rows must select, and build, every module that all selects."""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(os.path.dirname(HERE)).replace("\\", "/")

PS_FUNCTIONS = ("Resolve-ModuleSelection", "Get-ContentModules", "Get-DiscoveredModules", "Get-SelectionKind",
                "Get-ModuleCacheVariable", "Get-OrdinalSorted")
PS_LISTS = ("$script:RowsSpellModules", "$script:RowsSystemModules", "$script:InfrastructureModules")

PS_DRIVER = r"""
param($Installer, $Core, $Selection, $Off)
$ErrorActionPreference = "Stop"
$ast = [System.Management.Automation.Language.Parser]::ParseFile($Installer, [ref]$null, [ref]$null)
foreach ($s in $ast.EndBlock.Statements) {
    if ($s -is [System.Management.Automation.Language.AssignmentStatementAst] -and (@(LISTS) -ccontains $s.Left.Extent.Text)) { Invoke-Expression $s.Extent.Text }
    if ($s -is [System.Management.Automation.Language.FunctionDefinitionAst] -and (@(FUNCTIONS) -ccontains $s.Name)) { Invoke-Expression $s.Extent.Text }
}
$offList = @(); if ($Off -ne "none") { $offList = @($Off -split ",") }
$context = [pscustomobject]@{ Selection = $Selection; SourceDir = $Core; SourceRepoUrl = ""; BuildDir = "B"; Bots = "off"; BotsDir = "";
    ExtractEnabled = $false; VcpkgPrefix = ""; ConfiguredOffModules = $offList; OffModules = @(); CppOffModules = @();
    SelectedModules = @(); DiscoveredModules = @(); ModulesDeferred = $false; CmakeArgs = @() }
Resolve-ModuleSelection -Context $context
foreach ($m in $context.SelectedModules) { "selected $m" }
foreach ($m in $context.CppOffModules) { "cppoff $m" }
foreach ($a in $context.CmakeArgs) { "flag $a" }
"""

SH_DRIVER = r"""
set -euo pipefail
installer="$1"; CFG_SOURCE_DIR="$2"; CFG_SELECTION="$3"; CFG_MODULES_OFF="$4"
[[ "$CFG_MODULES_OFF" == "none" ]] && CFG_MODULES_OFF=""
CFG_MODULES_OFF="${CFG_MODULES_OFF//,/$'\n'}"
CFG_SOURCE_URL=""; CFG_BOTS="off"; CFG_BOTS_DIR=""; CFG_EXTRACT_ENABLED=0; CFG_DISCORD=0
OFF_MODULES=(); CONTENT_MODULES=(); CPP_OFF_MODULES=(); DISCOVERED_MODULES=(); SELECTED_MODULES=()
die() { echo "$*" >&2; exit 1; }
eval "$(tr -d '\r' < "$installer" | awk '
    /^(ROWS_SPELL_MODULES|ROWS_SYSTEM_MODULES|INFRASTRUCTURE_MODULES)=\(.*\)$/ { print }
    /^(in_list|join_by|module_cache_var|discover_modules|selection_kind|derive_cmake_flags|resolve_module_selection)\(\)/ { f = 1 }
    f { print; if ($0 ~ /^}$/) f = 0 }')"
resolve_module_selection
for m in "${SELECTED_MODULES[@]}"; do echo "selected $m"; done
for m in ${CPP_OFF_MODULES[@]+"${CPP_OFF_MODULES[@]}"}; do echo "cppoff $m"; done
for a in "${CMAKE_FLAGS[@]}"; do echo "flag $a"; done
"""


def find_bash():
    git = shutil.which("git")
    if os.name == "nt" and git:
        root = os.path.dirname(git)
        for _ in range(3):
            root = os.path.dirname(root)
            candidate = os.path.join(root, "bin", "bash.exe")
            if os.path.isfile(candidate):
                return candidate
    return shutil.which("bash")


def parse(output):
    result = {"selected": [], "cppoff": [], "flag": []}
    for line in output.splitlines():
        kind, _, value = line.strip().partition(" ")
        if kind in result:
            result[kind].append(value)
    return result


class ModuleSelection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        modules = os.path.join(CORE, "modules")
        cls.discovered = sorted(m for m in os.listdir(modules)
                                if m.lower() != "tortoisebots" and os.path.isdir(os.path.join(modules, m, "src")))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_ps(self, selection, off="none"):
        shell = shutil.which("powershell") or shutil.which("pwsh")
        if not shell:
            self.skipTest("no PowerShell")
        driver = os.path.join(self.tmp, "driver.ps1")
        quoted = lambda names: ",".join("'%s'" % n for n in names)
        with open(driver, "w", encoding="utf-8") as handle:
            handle.write(PS_DRIVER.replace("LISTS", quoted(PS_LISTS)).replace("FUNCTIONS", quoted(PS_FUNCTIONS)))
        args = [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", driver,
                os.path.join(HERE, "Install-Testlab.ps1"), CORE, selection, off]
        done = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return parse(done.stdout)

    def run_sh(self, selection, off="none"):
        bash = find_bash()
        if not bash:
            self.skipTest("no bash")
        args = [bash, "-c", SH_DRIVER, "driver", os.path.join(HERE, "setup-testlab.sh").replace("\\", "/"), CORE,
                selection, off]
        done = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return parse(done.stdout)

    def check(self, run):
        all_ = run("all")
        rows = run("rows")
        self.assertEqual(sorted(all_["selected"]), self.discovered)
        self.assertEqual(sorted(rows["selected"]), self.discovered)
        self.assertEqual(all_["cppoff"], [])
        self.assertTrue(rows["cppoff"])
        # the vanilla spell rules are C++ in every selection, never a content module
        self.assertIn("mod-spells-vanilla-rules", rows["selected"])
        self.assertNotIn("mod-spells-vanilla-rules", rows["cppoff"])
        self.assertLess(set(rows["cppoff"]), set(rows["selected"]))
        # the same configure arguments: the same compile definitions, module list and binaries
        self.assertEqual(rows["flag"], all_["flag"])
        self.assertIn("-DMODULE_MOD_WORLD_SAFE_LOCS=dynamic", rows["flag"])
        self.assertEqual(sorted(run("cpp", "mod-event-easter")["selected"]), self.discovered)
        return rows

    def test_mcm_builds_spell_and_system_modules(self):
        for run in (self.run_ps, self.run_sh):
            mcm = run("mcm", "none")
            infrastructure = {"mod-tortoise-db-scripts", "mod-world-safe-locs", "mod-instance-data-slot", "mod-lab",
                              "mod-probe", "mod-real", "mod-trttemplate"}
            self.assertEqual(sorted(mcm["selected"]), sorted(set(self.discovered) - infrastructure))
            self.assertFalse(mcm.get("cppoff"))
            self.assertIn("-DMODULE_MOD_SPELLS_ITEM=dynamic", mcm["flag"])
            self.assertIn("-DMODULE_MOD_MISCELLANEOUS=dynamic", mcm["flag"])

    def test_rows_builds_and_loads_what_all_does(self):
        ps = self.check(self.run_ps)
        sh = self.check(self.run_sh)
        self.assertEqual(sorted(ps["selected"]), sorted(sh["selected"]))
        self.assertEqual(sorted(ps["cppoff"]), sorted(sh["cppoff"]))


if __name__ == "__main__":
    unittest.main()
