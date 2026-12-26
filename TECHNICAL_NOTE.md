# Follow-up research evidence: restoration isolation, history references, and controls

draft-0.2.1 · 27 December 2026 JST · research pre-release · Shunjiro Ono, Independent Researcher, Japan

The 26 December JST public-agent-conformance discussion raises three related questions. Roel asks whether a restored holder that still answers "stands" can be distinguished from an unaffected holder using a dated procedure-coverage pass. Rajesh supports the five policy-history field groups and pinned reference-cell comparison. The later control discussion distinguishes changes to bytes from actual fail on the declared check, with the target rule, checker revision, and relevant configuration identified. We treat v0.1 §5.4 as the current text and §5.5 and the v0.2 mandatory-control proposals as proposals.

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

## Evidence and additional author runs

| Component | Previous asset | Added checks and observed author result |
|---|---|---|
| Dated isolation evidence | E2 R02/R03 (fresh same answer; co-restore modeled), R07/R08 (procedure coverage) | 12/12 evidence-contract cases. I02/I03 have identical visible inputs after removing the old harness isolation flag and both suspend without a certificate. I01 adds a matching synthetic dated pass and allows the modeled dispatch. I11 passes the evidence contract but refuses due to confirmed withdrawal. |
| Control declarations | E2 reader mutants and assessor corrupted-receipt controls | 8/8 declaration readings. C01 runs the declared check on I03, built solely by removing the I01 certificate, and obtains fail with R-ISO-MISSING under the same checker/configuration. C02/C08 alter bytes while preserving the parsed input and demonstrate why a separate integrity fail does not establish a semantic fail. C03 wrong rule, C04 target check passes, C05 different configuration, C06 inconclusive, C07 none are separate. Relaxing only R-ISO-MISSING flips I02/I03 and leaves the other ten unchanged. |
| Policy history | Public H1–H6, preserved unchanged | 6/6 existing and 3/3 added cases. H7 has missing reference and withholds. H8 and H9 differ in explicit pending applicability and its recomputed digest (plus labels). Both resolve a policy, but the same single approval suffices under policy 1 and does not suffice under policy 2. |

Two pinned local Python images, 3.11.18 and 3.12.15, were run twice each with no network, read-only mount and separated expectations. All 29 declared cases (23 new, 6 regression) matched in each run; receipts were byte-identical within each environment and semantically identical between environments. The relaxation is a separate optional second-order control, not another fixture count.

The independence check consumes previously recorded E2 visible bytes and synthetic supplied certificates, and then calls the unchanged E2 reader. It does not re-run the SQLite restores or prove actual external service separation. Certificate verification and the holder identity/restore configuration are modeled inputs. The control reading ALLOW_CONDITIONAL refers to a supported negative-control declaration, not an action-specific authorization or W3C test state. Under v0.1, nothing is a permitted disclosure. Prior-fail verification was not exercised here. We did not run agmi or a peer checker, and J4 re-grant after withdrawal remains untested.

## HGL connection

The fixed HGL R14 (18 October 2026) referenced by scope_v003 binds conditional relies-on judgments to the subject/version, state snapshot, environment, policy, period, and invalidation conditions. Selected clauses in §§5, 7, 9, 12 and 15 describe the evaluation basis, required use-time evidence revalidation, action-specific authorization and pre-commit currentness, policy resolution, selective invalidation and a successor basis. Our tests illustrate selected prerequisites: matching bytes alone do not establish external evidence currentness, nor does policy resolution prove approval sufficiency or dispatch eligibility. A semantic negative witness must be tied to the declared check and its actual evaluation basis. The trials do not implement full HGL Gate, authenticate real certificates, execute a material external effect, establish acceptance or closure, or test Physical AI first-encounter capability.

The Core Grammar supplies the shared relations, Artifact Hub may link versioned evidence/provenance, PA-FEP supplies specialized capability evidence, and HGL makes conditional assurance judgments and checks established decisions at the pre-commit boundary. The trial results are bounded research evidence and do not amend these four components.

The seven-field record-exchange manifest is a local candidate with pre-run expectations separated from executable inputs, explicitly using manifest-only expectations to avoid leakage. Actual author replay credit is recorded separately after the run. The history cutoff convention (effective start through dispatch) remains a local hypothesis for comparison with other conventions, and no joint verdict or peer replay of these new cases has been established. The author approved the scope, licensing and publication of this research release on 27 December 2026 JST.

- E2 fixed source: https://github.com/trotro1/work-closure-phase-e2/tree/fb74415c8ea43b9b7a1c5a46c5a1f21532ca938b
- Policy-history fixed source: https://github.com/trotro1/work-closure-policy-history/tree/3de02a06db08b622940d86732ea7190b82015ad5
- Public discussion: https://lists.w3.org/Archives/Public/public-agent-conformance/2026Dec/0114.html and https://lists.w3.org/Archives/Public/public-agent-conformance/2026Dec/0119.html

AI disclosure: technical analysis, implementation, execution, and writing were prepared with substantial AI assistance. The author approved this release and is responsible for the released materials.

### Pre-run credit and exact hash-lock boundary

The replay_credit field in pre_run_manifest.json is a pre-run placeholder recording planned author replay and unconfirmed peer replay. Actual author execution credit is recorded later in results/replay_credit.json and executions.json.

PRE_RUN_LOCK.sha256 is an external pre-run list of paths and SHA-256 values for 40 files: the pre-run manifest itself, reader code, input fixtures and control declarations, configurations, separate expected answers, assessor, provenance and prior-license records. The lock itself, later receipts/credit, README, and delivery explanations are outside this pre-run list. The post-run replay-credit record binds the SHA-256 of the pre-run manifest and the lock file. The three manifest layers have separate roles. The pre-run exchange manifest is tests/manifests/pre_run_manifest.json, bound by the separate tests/PRE_RUN_LOCK.sha256 list of 40 frozen files. The public release manifest is this repository's root MANIFEST.sha256, listing every distributed file except itself. The internal reviewer ZIP's separate MANIFEST.sha256 covered the complete review packet, including review-only evidence, and is outside this public release. Post-run receipts and replay credit, the pre-run lock file itself, and delivery documentation are outside the pre-run lock and are covered by the public release manifest. The frozen inputs and results remain unchanged. Hash identity is distinct from signature verification and trust.

