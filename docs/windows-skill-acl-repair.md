# Windows: opt-in managed Skill read-permission repair

## Scope

A live Windows host report showed that both the physical D: path and the
C: Junction failed in a read-only Codex sandbox, while the host account
could read the file. A narrowly scoped read/traverse grant to the existing
local CodexSandboxUsers group resolved chef-orchestrator. This is a
candidate repair for that specific condition, not a general sandbox bypass.

Use a reviewed checkout matching the installed version. This command
does not install or update Skills, move files, create a group, elevate,
change sandbox policy, grant write access, touch auth files, or edit
Junctions. The physical root must not be a link. Only official, installer-
managed Skills with hashes matching the checkout qualify. It rejects
reparse points and hard-linked files inside the selected trees.

## Preview, repair and rollback (PowerShell)

Preview the full official set, without writes:

~~~powershell
py -3 -m tools.quick_install --windows-acl preview --skills-root D:\AI\Skills
~~~

Select only a Skill whose sandbox read was actually denied. Review the
existing local group and its membership before consenting. Apply to that
Skill only, with a fresh journal in an existing directory outside the
Skills root:

~~~powershell
py -3 -m tools.quick_install --windows-acl apply --apply --skills-root D:\AI\Skills --acl-skill chef-orchestrator --acl-journal D:\AI\chef-acl-repair-01.json
~~~

Repeat --acl-skill to select more official Skills only when necessary.
File ACEs grant Read, directory ACEs grant ReadAndExecute (traversal).
These are direct non-inheriting ACEs; the parent root, unrelated Skills,
and future files are not granted rights. Existing ACEs and deny rules
are preserved. No group is created if it does not exist. The Windows
user must already have permission to change the relevant ACLs.

A local journal records the before/after DACL of every selected object
before any ACL write. Keep it private; it contains machine-specific
paths and SIDs. Do not commit it or publish it.

To reverse the same grant:

~~~powershell
py -3 -m tools.quick_install --windows-acl rollback --apply --skills-root D:\AI\Skills --acl-skill chef-orchestrator --acl-journal D:\AI\chef-acl-repair-01.json
~~~

Use the same checkout, physical root, selected Skills and original
journal. A failed or interrupted repair can be rolled back if the
objects and ACLs still match the recorded pre/post states. Unexpected
external changes block recovery rather than overwrite unrelated edits.
Do not blindly retry an ambiguous mutation. Stop concurrent installs
and updates before repair or rollback. This guards pre-existing
redirections, not hostile concurrent filesystem replacement.

## Acceptance

ACL_VERIFIED means the planned DACL states were read back, not that the
actual sandbox token can read all files. effective_sandbox_read remains
NOT_RUN. Run a separate real read-only CLI test with approval_policy=never,
verify selected Skill paths and their Junctions, ensure a neighboring
ungranted path stays denied, and test rollback. If ancestor access or
a deny ACE still blocks reads, stop and diagnose; do not expand the grant
to the whole drive or disable the sandbox.

Offline unit tests exercise scope, managed hashes, consent, journal
collision, simulated partial failure and rollback. Real Windows ACL
semantics and sandbox-token behavior require a Windows host acceptance
test. This proposal does not change default installer behavior.
