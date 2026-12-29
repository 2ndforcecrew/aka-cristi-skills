# Universal one-click update

The updater is for an **existing reviewed Git checkout**. Git and Python 3.11+ are required. It does not install dependencies or require administrator privileges.

## Windows 10/11 (PowerShell 7)

### Normal update (script already exists in the checkout)

Run from the repository root:

```powershell
pwsh -NoProfile -File ./update.ps1
```

### Bootstrap update (local checkout is older and has no update.ps1)

Run this block from the old repository root. It fetches the updater from the repository's configured `origin/main`, writes it to a temporary file, and runs it against the current checkout. It does not depend on the local `aka_skills` Python package.

```powershell
$repo = (Get-Location).Path
git fetch --no-tags origin main
if ($LASTEXITCODE -ne 0) { throw 'Git fetch failed; no working-tree files were changed.' }

$bootstrapScript = git show origin/main:update.ps1
if ($LASTEXITCODE -ne 0 -or -not $bootstrapScript) {
    throw 'Could not read update.ps1 from origin/main.'
}

$tempScript = Join-Path $env:TEMP "aka-cristi-update-$PID.ps1"
try {
    Set-Content -LiteralPath $tempScript -Value $bootstrapScript -Encoding utf8
    & pwsh -NoProfile -File $tempScript -RepoRoot $repo
    if ($LASTEXITCODE -ne 0) {
        throw "Updater stopped with exit code $LASTEXITCODE."
    }
}
finally {
    Remove-Item -LiteralPath $tempScript -Force -ErrorAction SilentlyContinue
}
```

The updater validates the configured origin, requires the `main` branch, refuses dirty working trees and non-fast-forward history, displays the change summary, and requires typing `UPDATE` before fast-forwarding. It then opens the existing interactive setup, which separately previews managed rules, Skills and agent-role changes and requires approval. Use `-SkipSetup` to update repository source only; use `-Apply` only when you explicitly want to skip the source-update confirmation prompt (the installer still uses its own interactive approval).

## macOS / Linux

```sh
sh ./update.sh
```

**Scope:** Source/file verification does not prove live Agent activation. The updater does not upload private workspace data, edit secrets, or claim runtime activation.

**Validation status:** The code change must pass repository CI and Windows PowerShell acceptance before being described as a verified release. No local-machine or live-agent acceptance is claimed here.
