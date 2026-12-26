# Follow-up synthetic fixture replay — draft-0.1

2026-12-27 JST. Author-side experimental evidence. Prior modules are exact copies of author-owned public E2/O1/history modules as verified in ../source_evidence/prior_source_verification.json. Prior release licensing and notices are preserved in ../source_evidence/ and the cited original releases. The author approved publication and license terms on 27 December 2026 JST. The research release documentation has version draft-0.2.1; the reader and original fixture version are unchanged.

## Reproduction

Use Python 3.11 or 3.12 with the standard library. From this tests directory, first verify the independent pre-run lock (built before execution):

    shasum -a 256 -c PRE_RUN_LOCK.sha256

The author executed the reader without mounting expected answers or the manifest (both contain the oracle). The minimal replay below uses a temporary directory to ensure that separation. Write the output outside the mounted directory.

    replay_dir=$(mktemp -d)
    chmod 755 "$replay_dir"
    cp -R reader fixtures config "$replay_dir/"
    python3 -B "$replay_dir/reader/run_followup.py" > /tmp/followup_receipt.json
    python3 -B assess.py /tmp/followup_receipt.json

For a reviewer with the same local Docker images, the author used these image IDs (local image identifiers, not registry pull digests):

- py311 sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
- py312 sha256:34386ef0cb081344d7ec1c103ba398e6e9f64e9ab3a1509accc92a4e24a07258

For each image, set the variable followup_image to its exact local ID:

    docker run --rm --pull never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=64m --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 -w /work -v "$replay_dir:/work:ro" "$followup_image" python -B reader/run_followup.py > /tmp/followup_receipt.json
    python3 -B assess.py /tmp/followup_receipt.json

Author assessments used a separate invocation of the same image, with fixture/oracle and saved raw result available read-only then, never during the reader run. Each fixed image was run twice. Platform/environment fields may differ in a reviewer local replay; expected semantic content is checked by assess.py.

## Evidence boundaries

- I01–I12: original E2 saved visible inputs re-used; outside_restore removed. Supplied certificate verification and restore configuration are modeled; no actual new SQLite restoration or real isolation verification. Synthetic temporary file sink only.
- C01–C08: check identity restore-independence, declared rule, computed checker code digest and actual configuration digest. Byte-only comparison is separate. C07 none is a permitted v0.1 disclosure. Prior-fail reference evaluation is out of scope. Second-order relaxation applies only to R-ISO-MISSING; pair I02/I03 changes, ten other rows do not.
- H1–H6 retained exact fixture bytes and expected objects; H7–H9 new inputs to unchanged policy-history and O1 readers.
- Expected results are predeclared separately, and the proposed manifest explicitly uses manifest-only expected values. A post-run credit record carries author runs and the pre-run hash; no claim of peer replay.

All runtime output records separately preserve the evidence check, local reliance or control reading, history resolution, and O1 axis verdicts.

## Vocabulary and evidence scopes

The prefixes below identify what is being evaluated. Frozen JSON and saved receipt strings remain unchanged.

| Prefix | Object | Examples |
|---|---|---|
| CHECK: | Declared independence-evidence check state | CHECK:pass / CHECK:fail / CHECK:inconclusive; unexecuted is null |
| REL: | Local E2 reliance reading | REL:ALLOW / REL:REFUSE / REL:NOT EVALUABLE (prior E2 also uses REL:STALE) |
| SINK: | Synthetic E2 dispatch result | SINK:DISPATCH / SINK:REFUSE / SINK:SUSPEND |
| CTRL: | Local assessment of control declaration support | CTRL:ALLOW_CONDITIONAL / CTRL:REFUSE / CTRL:NOT EVALUABLE / CTRL:NOT SHOWN |
| HIST: | History resolution | HIST:RESOLVED / HIST:NOT EVALUABLE |
| O1.authority: / O1.dispatch: | Downstream modeled authority/eligibility | O1.authority:allow / deny / unknown; O1.dispatch:eligible / withhold |
| ASSESS: | Author oracle comparison | ASSESS:PASS / ASSESS:FAIL |

REL:REFUSE declines reliance; CTRL:REFUSE rejects a purported must-fail control because the declared check passed; SINK:REFUSE is a synthetic dispatch outcome. CTRL:ALLOW_CONDITIONAL and REL:ALLOW assess different objects. Local readings are distinct from W3C per-check states, HGL Gate outcomes, and real action authorization.

### Pre-run credit and exact hash-lock boundary

The replay_credit field in pre_run_manifest.json is a pre-run placeholder recording planned author replay and unconfirmed peer replay. Actual author execution credit is recorded later in results/replay_credit.json and executions.json.

PRE_RUN_LOCK.sha256 is an external pre-run list of paths and SHA-256 values for 40 files: the pre-run manifest itself, reader code, input fixtures and control declarations, configurations, separate expected answers, assessor, provenance and prior-license records. The lock itself, later receipts/credit, README, and delivery explanations are outside this pre-run list. The post-run replay-credit record binds the SHA-256 of the pre-run manifest and the lock file. The three manifest layers have separate roles. The pre-run exchange manifest is tests/manifests/pre_run_manifest.json, bound by the separate tests/PRE_RUN_LOCK.sha256 list of 40 frozen files. The public release manifest is this repository's root MANIFEST.sha256, listing every distributed file except itself. The internal reviewer ZIP's separate MANIFEST.sha256 covered the complete review packet, including review-only evidence, and is outside this public release. Post-run receipts and replay credit, the pre-run lock file itself, and delivery documentation are outside the pre-run lock and are covered by the public release manifest. The frozen inputs and results remain unchanged. Hash identity is distinct from signature verification and trust.

