<!-- seldon:projection-revision a86f0aa4726eae9b (the tables and counts between seldon:projection markers are rendered from the graph by `seldon docs generate requirements`; change a requirement with `seldon req`, not here; AD-013-R2) -->
# Stakeholder requirements specification (StRS)

The tables below are generated. Each row is an `SRS_Requirement` in this project's Seldon graph, authored once with
`seldon req add --document docs/se/strs.md` and changed only with `seldon req update` (seldon AD-013-R1 to R6); `seldon docs
generate requirements` renders the blocks between the `seldon:projection` markers, and an edit inside them is refused at the
next render. The prose outside the markers is authored. Written by `seldon project new` (SEL-057), which authors no
requirement: they are the operator's needs.

<!-- seldon:projection view="counts" -->
3 requirements: 3 proposed; 3 with no verifying test
<!-- /seldon:projection -->

<!-- seldon:projection view="table" -->
| ID | Need | Source | Status |
|---|---|---|---|
| STR-001 | Every reader-facing product is reviewed as built (the rendered artifact, not its spec), and every sentence in it carries content: no authoring games. | operator 2026-11-02, reported at handoffs/2026-11-02_dn018_dn019_landed_v1_v2_built_v3_running.md#L75 (factory FAC-62 U-9a74c776; AR-004 docs/evidence/ar004/dispositions.yaml) | proposed; disposition: undecided |
| STR-002 | The operator rules on whether kg/schema.yaml gains an Obligation node type with force in {obligation, prohibition, permission, recommendation} or keeps Claim(normative), as staged in corpus/staging/proposed_schema/obligation_node_type.jsonl. | handoffs/2026-09-10_thread_close_harness_v5_rejudge_dispatched.md#L57, an operator item under schema invariant 4 (factory FAC-62 U-ed512802; AR-004 docs/evidence/ar004/dispositions.yaml) | proposed; disposition: undecided |
| STR-003 | Every framework indicator classed open_tooling (the eight rows of cc_tasks/2026-10-02_evidence_map_record_RESULT.md line 6) is measured on a cycle of record before any summary claims the measurement boundary. | DN-009 d6, docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L27 (factory FAC-62 U-89cd9ffb; AR-004 docs/evidence/ar004/dispositions.yaml) | proposed; disposition: undecided |
<!-- /seldon:projection -->
