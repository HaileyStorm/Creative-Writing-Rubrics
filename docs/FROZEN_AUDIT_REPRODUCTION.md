# Reproducing the frozen full-leaf audit

The [full-leaf structural audit](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-full-leaf-structural-audit-v1/README.md) describes the registry at its pinned historical parent. Its `generate.py --check` requires the corresponding registry, bundles, module sources, audit package and Git objects. It is not a check of the current registry. Running it from a later revision can fail with `Frozen input hash mismatch`; that failure alone does not show that the original audit is corrupt.

The full audit package at commit `9298a3f8577bd79fce7b1681d104d37f1788b9e4` was checked with its historical inputs. Its contract binds parent `8970e0903cbec50cf62dbbc9e22b1cb7988c988b`. The following PowerShell example exports only the needed tracked files into a fresh temporary directory, then runs the verifier using the original repository's Git object database. Run it from a CWR checkout containing both commits, with Git, Python 3 and `tar` available. It neither changes the checkout nor runs a provider.

```powershell
$auditRepo = (git rev-parse --show-toplevel).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Run from a CWR Git checkout.' }
$auditGit = (git rev-parse --absolute-git-dir).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Git directory unavailable.' }
$auditDir = Join-Path $env:TEMP ('cwr-frozen-audit-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $auditDir -ErrorAction Stop | Out-Null
$auditTar = Join-Path $auditDir 'source.tar'
$savedGitDir = $env:GIT_DIR
$savedNoFetch = $env:GIT_NO_LAZY_FETCH
try {
    $env:GIT_DIR = $auditGit
    $env:GIT_NO_LAZY_FETCH = '1'
    git -C $auditRepo archive --format=tar --output=$auditTar 9298a3f8577bd79fce7b1681d104d37f1788b9e4 registry bundles evaluation-results/hbq-full-leaf-structural-audit-v1
    if ($LASTEXITCODE -ne 0) { throw 'Historical Git objects are unavailable.' }
    tar -xf $auditTar -C $auditDir
    if ($LASTEXITCODE -ne 0) { throw 'Archive extraction failed.' }
    python -B (Join-Path $auditDir 'evaluation-results/hbq-full-leaf-structural-audit-v1/generate.py') --check
    if ($LASTEXITCODE -ne 0) { throw 'Frozen audit verification failed.' }
    Write-Output "Frozen audit verified in $auditDir"
} finally {
    $env:GIT_DIR = $savedGitDir
    $env:GIT_NO_LAZY_FETCH = $savedNoFetch
}
```

The temporary directory remains for inspection. Verification checks the frozen inputs, parent Git bindings and generated outputs; it does not establish that the historical inventory covers the current registry, validate any literary judgment, or select a remedy. A current-registry audit requires a separately versioned run and review.
