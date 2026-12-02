"""Explicit, preview-first Windows ACL repair for managed CHEF Skills.

No elevation, group creation, model calls or sandbox configuration changes.
Only direct ACLs on verified physical Skill objects are changed. Effective
sandbox access is a separate live acceptance test, never inferred from ACLs.
"""
import base64
import json
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path

from tools import skill_installer
from tools.fs_safety import checked_path

GROUP = "CodexSandboxUsers"
MAX_OBJECTS = 5000

# Fixed script; paths and ACL data enter through JSON, never executable code.
_PS = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
try {
    $req = Get-Content -LiteralPath $env:AKA_ACL_REQUEST -Raw -Encoding UTF8 | ConvertFrom-Json
    $sid = (Get-LocalGroup -Name 'CodexSandboxUsers' -ErrorAction Stop).SID
    if ($sid.Value -notmatch '^S-1-5-21-(\d+-){3}\d+$') { throw 'Not a local group SID' }
    if ($req.sid -and $req.sid -ne $sid.Value) { throw 'Group SID changed' }
    $section = [System.Security.AccessControl.AccessControlSections]::Access
    function Get-SafeAcl($path) {
        $item = Get-Item -LiteralPath $path -Force
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Reparse point' }
        $acl = Get-Acl -LiteralPath $path
        if (-not $acl.AreAccessRulesCanonical) { throw 'Noncanonical DACL' }
        $raw = [System.Security.AccessControl.RawSecurityDescriptor]::new($acl.GetSecurityDescriptorBinaryForm(), 0)
        if ($null -eq $raw.DiscretionaryAcl) { throw 'Null DACL requires manual review' }
        return $acl
    }
    function Normalize-Sddl($sddl) {
        # Canonical ACE-set comparison. Windows rewrites a descriptor
        # when it is written back: the SE_DACL_AUTO_INHERITED (AI)
        # control flag appears, and inherited ACEs are materialized as
        # explicit copies alongside the inherited ones. Exact SDDL
        # string equality therefore fails on descriptors that are
        # semantically identical (run 46782733477: grant landed, yet
        # 'ACL verification failed' on the AI flag alone). Compare the
        # ACE set instead: drop control flags, drop the inherited (ID)
        # marker, dedupe, sort. Unparseable input returns raw, so a
        # comparison degrades to the old exact check, never to a pass.
        if ([string]::IsNullOrEmpty($sddl) -or -not $sddl.StartsWith('D:')) { return $sddl }
        $first = $sddl.IndexOf('(')
        if ($first -lt 0) { return $sddl }
        $aces = [System.Collections.Generic.HashSet[string]]::new()
        foreach ($m in [regex]::Matches($sddl.Substring($first), '\([^()]*\)')) {
            $parts = $m.Value.Substring(1, $m.Value.Length - 2) -split ';'
            if ($parts.Count -ne 6) { return $sddl }
            $parts[1] = $parts[1] -replace 'ID', ''
            [void]$aces.Add(($parts -join ';'))
        }
        if ($aces.Count -eq 0) { return 'D:' }
        return 'D:(' + (($aces | Sort-Object) -join ')(') + ')'
    }
    function Proposed($acl, $path) {
        $item = Get-Item -LiteralPath $path -Force
        $rights = [System.Security.AccessControl.FileSystemRights]::Read
        if ($item.PSIsContainer) {
            $rights = [System.Security.AccessControl.FileSystemRights]::ReadAndExecute
        }
        $mask = 0
        foreach ($r in $acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier])) {
            if ($r.IdentityReference.Value -eq $sid.Value -and
                $r.AccessControlType -eq 'Allow' -and
                ($r.PropagationFlags -band [System.Security.AccessControl.PropagationFlags]::InheritOnly) -eq 0) {
                $mask = $mask -bor [int]$r.FileSystemRights
            }
        }
        if (($mask -band [int]$rights) -ne [int]$rights) {
            $rule = [System.Security.AccessControl.FileSystemAccessRule]::new(
                $sid, $rights,
                [System.Security.AccessControl.InheritanceFlags]::None,
                [System.Security.AccessControl.PropagationFlags]::None,
                [System.Security.AccessControl.AccessControlType]::Allow)
            $acl.AddAccessRule($rule)
        }
        return Normalize-Sddl($acl.GetSecurityDescriptorSddlForm($section))
    }
    $results = @()
    # Validate all ACLs and all journal transitions before the first write.
    foreach ($row in @($req.rows)) {
        $path = [string]$row.path
        $acl = Get-SafeAcl $path
        $current = Normalize-Sddl($acl.GetSecurityDescriptorSddlForm($section))
        if ($req.mode -eq 'plan') {
            $after = Proposed $acl $path
            $results += [pscustomobject]@{path=$path; before=$current; after=$after}
            continue
        }
        $acl.SetSecurityDescriptorSddlForm([string]$row.before, $section)
        if ((Proposed $acl $path) -cne [string]$row.after) { throw 'Invalid journal transition' }
        if ($req.mode -eq 'apply') { $from = $row.before; $to = $row.after }
        elseif ($req.mode -eq 'rollback') { $from = $row.after; $to = $row.before }
        else { throw 'Invalid mode' }
        if ($current -cne $from -and $current -cne $to) { throw 'External ACL change' }
    }
    if ($req.mode -ne 'plan') {
        foreach ($row in @($req.rows)) {
            $path = [string]$row.path
            if ($req.mode -eq 'apply') { $from = $row.before; $to = $row.after }
            else { $from = $row.after; $to = $row.before }
            $acl = Get-SafeAcl $path
            $current = Normalize-Sddl($acl.GetSecurityDescriptorSddlForm($section))
            if ($current -ceq $to) { continue }
            if ($current -cne $from) { throw 'ACL changed' }
            # On apply, mutate the live ACL directly. Re-importing its
            # SDDL can reconstruct inherited ACEs and descriptor flags.
            # Keep the reviewed plan as the exact verification target.
            if ($req.mode -eq 'apply') {
                if ((Proposed $acl $path) -cne [string]$to) { throw 'Invalid journal transition' }
            } else {
                # Rollback restores the journaled state by removing what
                # apply added, not by re-importing the "before" SDDL:
                # importing an SDDL rewrites inherited ACEs as explicit
                # ones and flips descriptor flags, so the restored
                # descriptor would never match the journal. Remove the
                # granted rule and any explicit rule that duplicates an
                # inherited rule (the materialized copies left by the
                # apply write); effective access is preserved by the
                # inherited twin. Refuse when the group already had
                # pre-existing access, so rollback never deletes access
                # it did not grant.
                if ([string]$to -match [regex]::Escape($sid.Value)) { throw 'Pre-existing group access' }
                $rules = @($acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier]))
                $inherited = @($rules | Where-Object { $_.IsInherited })
                foreach ($rule in @($rules | Where-Object { -not $_.IsInherited })) {
                    $isGrant = $rule.IdentityReference.Value -eq $sid.Value -and
                        $rule.AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and
                        $rule.InheritanceFlags -eq [System.Security.AccessControl.InheritanceFlags]::None -and
                        $rule.PropagationFlags -eq [System.Security.AccessControl.PropagationFlags]::None
                    $duplicatesInherited = @($inherited | Where-Object {
                        $_.IdentityReference.Value -eq $rule.IdentityReference.Value -and
                        $_.AccessControlType -eq $rule.AccessControlType -and
                        [int]$_.FileSystemRights -eq [int]$rule.FileSystemRights -and
                        $_.InheritanceFlags -eq $rule.InheritanceFlags -and
                        $_.PropagationFlags -eq $rule.PropagationFlags }).Count -gt 0
                    if ($isGrant -or $duplicatesInherited) { [void]$acl.RemoveAccessRule($rule) }
                }
            }
            Set-Acl -LiteralPath $path -AclObject $acl -ErrorAction Stop
            if ((Normalize-Sddl((Get-SafeAcl $path).GetSecurityDescriptorSddlForm($section))) -cne $to) { throw 'ACL verification failed' }
        }
        # Verify every final descriptor after all writes: parent ACL updates
        # can affect inherited entries in a descendant.
        foreach ($row in @($req.rows)) {
            if ($req.mode -eq 'apply') { $expected = $row.after }
            else { $expected = $row.before }
            if ((Normalize-Sddl((Get-SafeAcl ([string]$row.path)).GetSecurityDescriptorSddlForm($section))) -cne $expected) {
                throw 'Final scope ACL verification failed'
            }
        }
    }
    [pscustomobject]@{sid=$sid.Value; rows=@($results)} | ConvertTo-Json -Depth 5 -Compress
} catch {
    # Exception type and source line only; no paths, SIDs or descriptors in logs.
    $known = @('External ACL change', 'ACL changed', 'ACL verification failed',
               'Final scope ACL verification failed', 'Invalid journal transition',
               'Noncanonical DACL', 'Null DACL requires manual review', 'Reparse point',
               'Group SID changed', 'Not a local group SID', 'Invalid mode',
               'Pre-existing group access')
    $code = 'UNCLASSIFIED'
    if ($known -contains $_.Exception.Message) { $code = $_.Exception.Message.Replace(' ', '_') }
    [Console]::Error.WriteLine(('ACL_FAILURE:{0}:{1}:{2}' -f $_.Exception.GetType().Name, $_.InvocationInfo.ScriptLineNumber, $code))
    exit 1
}
"""


def _powershell_env(exe, request):
    # The fixed executable is Windows PowerShell 5.1, even when Python
    # was launched from pwsh 7. Do not inherit incompatible PS7 module
    # paths or user module overrides. Use only its built-in modules.
    return {**os.environ, "AKA_ACL_REQUEST": str(request),
            "PSModulePath": str(exe.parent / "Modules")}


def _backend(mode, rows, sid=None):
    if os.name != "nt":
        raise ValueError("Windows only")
    exe = checked_path(Path(os.environ["SystemRoot"]) / "System32" /
                       "WindowsPowerShell" / "v1.0" / "powershell.exe")
    with tempfile.TemporaryDirectory(prefix="chef-acl-") as tmp:
        request = Path(tmp) / "request.json"
        request.write_text(json.dumps({"mode": mode, "rows": rows, "sid": sid}),
                           encoding="utf-8")
        env = _powershell_env(exe, request)
        cmd = base64.b64encode(_PS.encode("utf-16-le")).decode("ascii")
        try:
            cp = subprocess.run([str(exe), "-NoProfile", "-NonInteractive",
                                 "-EncodedCommand", cmd], env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=180, check=False)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("ACL backend timed out; inspect journal before retry") from exc
        if cp.returncode:
            diagnostic = re.search(r"ACL_FAILURE:([A-Za-z0-9_]+):([0-9]+):([A-Za-z0-9_]+)",
                                   cp.stderr.decode("utf-8", errors="replace"))
            reason = ":".join(diagnostic.groups()) if diagnostic else "UNCLASSIFIED"
            raise ValueError("ACL backend blocked: " + reason)
        return json.loads(cp.stdout.decode("utf-8-sig"))


def _walk_error(exc):
    raise exc


def _inventory(root, names):
    from tools import quick_install
    root = checked_path(root)
    if not names or len(set(names)) != len(names) or not set(names) <= set(quick_install.SKILLS):
        raise ValueError("Only unique official Skill names are allowed")
    if not root.is_dir():
        raise ValueError("Skills root does not exist")
    paths, hashes = [], {}
    for name in sorted(names):
        target = checked_path(root / name)
        verified = skill_installer.verify(name, "directory", root)
        source = skill_installer.package(quick_install.skill_source(name))
        if verified["sha256"] != source["sha256"]:
            raise ValueError("Installed content differs from reviewed checkout")
        hashes[name] = verified["sha256"]
        paths.append(str(target))
        for folder, dirs, files in os.walk(target, followlinks=False, onerror=_walk_error):
            dirs.sort()
            for child in dirs + sorted(files):
                p = checked_path(Path(folder) / child)
                st = p.lstat()
                if not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
                    raise ValueError("Unsupported object")
                if stat.S_ISREG(st.st_mode) and st.st_nlink != 1:
                    raise ValueError("Hard-linked file forbidden")
                paths.append(str(p))
                if len(paths) > MAX_OBJECTS:
                    raise ValueError("Too many objects")
    return root, hashes, paths


def _journal_path(path, root):
    p = checked_path(path)
    if p == root or root in p.parents or not p.parent.is_dir():
        raise ValueError("Journal must be outside Skills root in an existing directory")
    return p


def _validate_rows(rows, paths):
    if not isinstance(rows, list) or len(rows) != len(paths):
        raise ValueError("Incomplete ACL plan")
    if not all(isinstance(row, dict) for row in rows) or [row.get("path") for row in rows] != paths:
        raise ValueError("ACL plan path mismatch")
    for row in rows:
        if set(row) != {"path", "before", "after"} or not all(
            isinstance(row[k], str) and row[k] for k in ("before", "after")
        ):
            raise ValueError("Invalid ACL plan")


def execute(root, names, *, mode="preview", journal=None, backend=None):
    if backend is None:
        if os.name != "nt":
            return {"status": "NOT_APPLICABLE", "activation": "NOT_RUN"}
        backend = _backend
    if mode not in ("preview", "apply", "rollback"):
        raise ValueError("Invalid mode")
    root, hashes, paths = _inventory(root, names)
    summary = {"group": GROUP, "rights": "file read; directory read/traverse",
               "skills": list(hashes), "objects": len(paths),
               "activation": "NOT_RUN", "effective_sandbox_read": "NOT_RUN"}
    if mode == "rollback":
        if journal is None:
            raise ValueError("Rollback needs original journal")
        p = _journal_path(journal, root)
        saved = json.loads(p.read_text(encoding="utf-8"))
        if (saved.get("version") != 1 or saved.get("root") != str(root)
                or saved.get("hashes") != hashes):
            raise ValueError("Journal scope or installed content changed")
        rows = saved["rows"]
        _validate_rows(rows, paths)
        backend("rollback", list(reversed(rows)), saved["sid"])
        return {**summary, "status": "ACL_ROLLED_BACK"}
    plan = backend("plan", [{"path": path} for path in paths])
    rows = plan["rows"]
    _validate_rows(rows, paths)
    changed = sum(row["before"] != row["after"] for row in rows)
    summary["objects_requiring_grant"] = changed
    if mode == "preview":
        return {**summary, "status": "PREVIEW"}
    if journal is None:
        raise ValueError("Apply needs a new rollback journal")
    p = _journal_path(journal, root)
    if _inventory(root, names) != (root, hashes, paths):
        raise ValueError("Installed content changed after preview")
    # Exclusive creation prevents overwriting evidence from an earlier run.
    with p.open("x", encoding="utf-8") as handle:
        json.dump({"version": 1, "root": str(root), "hashes": hashes,
                   "sid": plan["sid"], "rows": rows}, handle, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        backend("apply", rows, plan["sid"])
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        # Only fixed-format backend diagnostics may be surfaced; no local
        # paths, descriptors or arbitrary exception text in the reason.
        diagnostic = re.fullmatch(r"ACL backend blocked: ([A-Za-z0-9_]+:[0-9]+:[A-Za-z0-9_]+|UNCLASSIFIED)", str(exc))
        reason = diagnostic.group(1) if diagnostic else type(exc).__name__
        # Never retry a possibly partial mutation; leave durable recovery evidence.
        return {**summary, "status": "ACL_RECOVERY_REQUIRED", "journal": str(p),
                "reason": reason}
    return {**summary, "status": "ACL_VERIFIED", "journal": str(p)}
