# Private AAMLAD source snapshot and reviewer release

Repository: [avos-rnd/argsort-ties-spectral](https://github.com/avos-rnd/argsort-ties-spectral).
Target tag: `aamlad-2026-review-20261013`.
Target [private release](https://github.com/avos-rnd/argsort-ties-spectral/releases/tag/aamlad-2026-review-20261013).
This document specifies the prepared release; it does not assert that the tag or release
already exists. Repository visibility must stay private. GitHub links require authorized
access; reviewers can instead receive the self-contained archive through the submission system.

## Assets

| Asset | Contents |
|---|---|
| `paper2-ranking.pdf` | Current anonymous, 15-page LNCS manuscript, including references and the confirmed no-competing-interests declaration |
| `paper2-ranking-artifacts.zip` | Complete reviewer package: LaTeX/figures, code, source notebooks, stored summaries, retained full revision records and provenance manifests |
| `METADATA.txt` | This paper's title, abstract, keywords, withheld author information and declared interests |
| `RELEASE_MANIFEST.json` | Exact source commit, asset hashes/bytes, PDF identity and disclosed reviewer-copy transformations |
| `SHA256SUMS.txt` | SHA-256 for the other four assets, without a circular self-checksum |

The combined lightweight source ZIP is a separate local deliverable, not an asset promised
by this per-paper release. The artifact ZIP supplies LaTeX and source code, so a second
source archive is unnecessary. GitHub's automatic source archive contains tracked files;
it does not substitute for the complete reviewer package and its extra `fullruns/` records.

## Snapshot and verification

Create the release from the exact clean source commit recorded in the manifest. Update
`main` by a normal fast-forward only after fetching and confirming its ancestry; do not
force-push. Preserve the historical `review-addendum` and `revision-1` branches and manuscript
directories. A remote advance requires a fresh ancestry check before publishing.

Before uploading, verify `SHA256SUMS.txt`, the manifest's source commit and each asset's
hash/byte count. The PDF must match `manuscript_aamlad/main.pdf` at the recorded snapshot.
The reviewer ZIP is derived from that snapshot plus retained accepted run records. Its
manifest discloses removal of owner-identifying URLs, personal paths or redundant embedded
download archives; measured CSV/NPZ values remain unchanged. Original historical records
stay intact in the private repository. No permanent public archive is claimed.

After creation, verify the remote tag target, private visibility and all five uploaded
assets. Downloaded artifacts should pass the supplied checksums. Preparation and upload
do not imply AAMLAD submission, acceptance, publication, or approval by every author.
The final author composition and Meteor anonymity/upload requirements are separate tasks.

Only documentation and reviewer setup changed in the October packaging cycle. Scientific
experiments and tests were not rerun; processor-specific results require the documented
NumPy version and dispatch path. See [REPRODUCING.md](REPRODUCING.md) and
[AAMLAD_ARTIFACTS.md](AAMLAD_ARTIFACTS.md) for the actual analysis and artifact boundaries.
