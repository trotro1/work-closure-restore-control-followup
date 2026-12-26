# Work Closure follow-up: restore-isolation evidence, control declarations, policy history

**Research pre-release draft-0.2.1** · 27 December 2026 JST
Shunjiro Ono · Independent Researcher, Japan

This package provides a bounded synthetic experiment following public-agent-conformance discussions of 25–26 December. The author approved the scope, licensing and publication on 27 December 2026 JST. The experimental implementation, frozen inputs, expectations and saved 27 December author receipts are the same bytes as the initial reviewed candidate. The updated documentation clarifies vocabulary, manifest layers and provenance.

## Results and starting points

| Component | Cases per run | Saved author result |
|---|---:|---|
| Independence evidence contract | 12 new | 12/12 matched |
| Control declarations | 8 new | 8/8 matched |
| Policy-history reference | 3 new and 6 preserved | 9/9 matched |

Two pinned local Python images (3.11.18 and 3.12.15) were each executed twice. All 29 declared cases (23 new and 6 regression) matched in each run. The output bytes match twice within either environment and semantic results match between environments. A separate second-order rule-isolation probe changes exactly I02/I03 when R-ISO-MISSING is relaxed, and leaves the remaining ten unchanged.

- I02/I03 share identical reader-visible input, despite different historical E2 seeds R03/R02. Their modeled reliance reading is NOT EVALUABLE without a dated certificate.
- C01 supplies the built-to-fail I03 to the same declared check as the positive I01, producing state fail with the expected rule. The byte-only control C02 and the separate integrity check C08 do not witness semantic failure.
- H7 lacks a history reference. H8/H9 have an explicit pending-order applicability difference with a matching digest in each and the same single approval. They resolve different policies, yielding different approval and dispatch readings.

The prefixes and local decision scopes are defined in [TECHNICAL_NOTE.md](TECHNICAL_NOTE.md) and [tests/README.md](tests/README.md). The unprefixed strings in the historical JSON remain exact. REL:REFUSE, SINK:REFUSE, and CTRL:REFUSE assess different objects. CTRL:ALLOW_CONDITIONAL concerns support for a negative-control declaration and does not authorize an action.

## Files and replay

- TECHNICAL_NOTE.md: question mapping, outcome categories, source limits, HGL connection.
- tests/reader/: new reader and runner, plus exact prior E2 and O1/history modules.
- tests/fixtures/, tests/expected/, tests/config/: executable inputs, separately frozen oracle, and configuration pins.
- tests/manifests/pre_run_manifest.json: candidate record-exchange metadata; manifest-only expected answers to keep the actual reader inputs free of oracle values.
- tests/PRE_RUN_LOCK.sha256: 40 file paths and hashes of pre-run inputs, code, expectation and provenance including the pre-run manifest itself. The lock itself is external to the list. Later results, README and delivery explanations are not members of this list.
- tests/results/: all four raw author receipts, separate assessments, execution metadata and post-run replay credit. Pre-run replay_credit signifies planned author execution only, not a prior observed replay; the post-run record binds the manifest and lock digest.
- source_evidence/: prior authored E2 original raw receipt and policy expected objects, source verification plus original license/notice records. Original modules and retained H1–H6 confirm against the cited public commits.
- SOURCE_REFERENCES.md: public sources and fixed release references.
- LICENSES.md, NOTICE, licenses/: approved release scope and attribution; previous approved licenses retained.
- MANIFEST.sha256: public release manifest, covering the exact distributed files excluding itself.

The three manifest layers have separate roles. The pre-run exchange manifest is tests/manifests/pre_run_manifest.json, bound by the separate tests/PRE_RUN_LOCK.sha256 list of 40 frozen files. The public release manifest is this repository's root MANIFEST.sha256, listing every distributed file except itself. The internal reviewer ZIP's separate MANIFEST.sha256 covered the complete review packet, including review-only evidence, and is outside this public release. Post-run receipts and replay credit, the pre-run lock file itself, and delivery documentation are outside the pre-run lock and are covered by the public release manifest.

Run the steps in [tests/README.md](tests/README.md) from the tests directory. The reader requires only the Python standard library and runs without access to the expected answers; the assessor checks the saved receipt separately. The two local Docker image IDs, network-disabled commands, and saved results are supplied for reproducibility. An alternative Python environment may reproduce semantic results without identical environment metadata.

## Limitations

The independence evidence trials consume saved E2 visible input, remove the original ground-truth isolation flag, and supply synthetic certificates. The earlier SQLite restores were not rerun; their saved measurements remain available from the original public asset. Actual holder isolation, certificate authenticity and verification authority are modeled prerequisites. Real action authorization, execution, production validation, accept/acknowledge/close operations, and implementation of the complete HGL Gate are outside these trials. J4 re-grant after withdrawal is still untested. The policy-history effective-start cutoff is a local comparison hypothesis. The declared-control readings are local, not a new W3C result vocabulary. No agmi run, peer reproduction of this package, merged corpus decision, or organizational adoption is claimed.

The author owns the authored synthetic assets; public third-party discussion is referenced. No third-party source copies or private correspondence are incorporated into this release.

AI disclosure: technical research, implementation, execution and writing were prepared with substantial AI assistance. The author approved this release and is responsible for the released materials.
