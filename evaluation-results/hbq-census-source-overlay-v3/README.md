# Protocol-specific census source overlay V3

This standalone, provider-free code checks a fixed historical source-link
protocol. It is not a generic census engine, a collection launcher or a new
scoring policy. Run from this directory using Python3.10+ and a trusted Git
installation supporting `--no-lazy-fetch` (verified locally with Git2.53).
No third-party Python dependency is required.

Only code, this guide and invented behavioral fixtures are supplied. **The
required private metadata inputs, original reference artifacts and actual
outputs are not supplied. Real results cannot be reproduced from code alone.**

## Fixed scope and required inputs

`overlay_v3.py` consumes exactly pinned V9 registry metadata, the reviewed
remaining18 source-link packet, eight prior census reports, a V5 Sol historical
public-byte-check receipt and a V6 public declaration. Hashes, protocol names,
package identities and expected membership geometry are part of the source-bound
contract; they are not portable research data. The CLI also needs a local Git
object database containing any public-source objects it is to check. It never
fetches missing objects or substitutes worktree files.

The output indexes54 unresolved declaration IDs. The earlier34 are reconstructed
from retained report membership, V5 Sol adds one distinct receipt and V6 adds
one distinct declaration, alongside the18 packet assessments. Those groups must
be disjoint and exactly cover the fixed54. Every original disposition remains
unresolved. Metadata membership does not establish verified source bytes for
all54, and source links, copies and overlapping namespaces are not new votes.

Evidence strength is explicit:

- Retained reports are lead metadata. Historical reported byte matches are not
  newly opened or rechecked private artifacts; their pointers are not followed.
- V5's historical byte-check receipt stays distinct from current checks of four
  named local Git objects. Missing objects remain unverified and differing bytes
  reject; no historical execution receipt is invented.
- V6 is a declaration of executor commit/hash without a bound executor path or
  supplied independent byte-check receipt, so its executor is not rechecked.
- Packet18 checks distinguish verified object bytes, frozen registry commitment
  matches, packet-declared semantic relationships and lexical occurrences.
  A literal check is true for an observed hit, false only for complete verified
  declaration coverage without a hit, otherwise null.

No historical source code is executed or provider contacted. Referenced private
targets, judgments and held-request bodies are not traversed or opened. Named
public Git objects are read in full for hashing, including opaque result/manifest
objects, without interpreting their payloads. Supplied metadata itself must be
authorized for local access.

## Supplement: historical source bytes

The original V3 overlay above is unchanged. A separate check now
identifies the V6 Descendant 15 Sol veto executor: the bytes of
`hbq-human-alignment-optimizer-v6-desc15-referent-sol-veto-exec-v1/executor.py`
under `evaluation-results/` at commit `cf9c58665eb33bb3b83264d1e9272c7e030cb18b`
match the result contract's executor SHA-256. The path was recovered
from the commit, not supplied by that contract.

From this directory, run with a local repository containing the history:

```text
python -B check_source_pairs.py /path/to/CWR
```

[Source pairs](source-pairs.json) records the eight paired commit and
SHA-256 fields found directly under `pins` in four public study contracts.
Each path came from matching the declared digest to a changed Python
file or result JSON in that commit. Four Fresh96 references use short
commit IDs in the contract; the manifest fixes their full resolutions.
The checker verifies contract bytes and pins before reading each named
Git object. It does not rely on the current executor files.

| Declaring study | Matched objects in retained full history |
|---|---:|
| V6 Descendant 15 Sol veto result | 1/1 |
| V6 Descendant 13 Sol result and nonwinner extension result | 3/3 |
| V10 Fresh96 Sol execution contract | 4/4 |

The shallow checkout returned eight unverified rows and exit code 1.
Unavailable Git reads remain unverified; differing digests fail the check.
These are source links, not eight independent studies or eight resolved
declarations. They do not prove which code ran, validate private inputs,
recover native attempts or change the 54 historical dispositions.

## Invented acceptance

```
python -B -m unittest -v test_overlay_base_offline test_overlay_v3
```

The base fixtures test exact membership, unavailable/changed object handling,
three-valued partial-coverage checks and preservation of dispositions. V3 fixtures
isolate the added34+1+1 join over a stand-in for the base output. Fake Git checks
both helpers' child environment/options, one-call missing-object behavior and
raw-byte return without invoking real Git or a network. These are invented
checks, not real census acceptance or proof of provider/host behavior.

## Authorized local regeneration

```
python -B overlay_v3.py --registry <pinned-v9-registry.json> --evidence <pinned-remaining18-packet.json> --prior-root <eight-pinned-census-files-directory> --v5-receipt <pinned-v5-sol-receipt.json> --v6-declaration <pinned-v6-study-contract.json> --repository <local-Git-checkout> --output <fresh-private-output-directory>
```

Use quoted local paths on Windows. Input/dependency hashes are checked and files
are rechecked for drift before create-only output. Do not replace missing evidence
with fabricated inputs, edit expected pins to imply the same protocol, or
reinterpret an earlier output under the new source identity. File hashes are
file evidence, not loaded-code authentication. The internal
`overlay_base_offline.py` is a versioned dependency, not a separate public CLI.

## Offline and disclosure limits

Both helpers pass `--no-lazy-fetch` and override child `GIT_NO_LAZY_FETCH=1`.
They also disable replacement refs, pager, optional locks, fsmonitor, external
diffs and text conversion. Reads use exact `commit:path` objects, no checkout
filters, hooks, remote operation, automatic retry or Git mutation. Missing
objects stay unavailable. These controls assume trusted Git and local host;
**they are not an OS network sandbox**. They make **no retroactive no-fetch claim**
about earlier V1/V2 implementations or runs, whose bytes and meanings remain
unchanged. V3's base source pin and output schema identify this revision.

Matching an object in a local Git database does **not** establish that it is
currently publicly available, that a public remote serves it, that it ran, or
that its licensing permits redistribution. This package supplies no referenced
source objects; independently check access, provenance and applicable licenses
before sharing any such object.

Real outputs can contain sensitive package, source and historical lineage
metadata. **Outputs require separate disclosure review; code publication does
not authorize publishing inputs or outputs.** Nothing here proves source
identity/authenticity, private output correctness, native admission, human
validity, independent votes, physical-contact totals, global completeness,
settlement, capacity or writer quiescence.

Git option references: [Git2.53](https://git-scm.com/docs/git/2.53.0) and
[git-show](https://git-scm.com/docs/git-show).
