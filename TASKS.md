# TASKS: Detailed Task Breakdown

20 granular tasks with effort estimates and dependencies.

---

## Task List

| ID | Task | Effort | Dependencies | Status |
|----|------|--------|--------------|--------|
| T-01 | Read benefits_policies.md + sample_questions.csv | 2h | None | ✅ Done |
| T-02 | Document chunking strategy in DESIGN_NOTE.md | 1h | T-01 | ✅ Done |
| T-03 | Document embedding model choice in DESIGN_NOTE.md | 1h | T-01 | ✅ Done |
| T-04 | Document similarity threshold rationale (0.40) | 1h | T-01 | ✅ Done |
| T-05 | Create README.md skeleton | 2h | T-01 | ✅ Done |
| T-06 | Create SPEC.md (requirements & test mapping) | 3h | T-01 | ✅ Done |
| T-07 | Create PLAN.md (architecture & timeline) | 2h | T-01 | ✅ Done |
| T-08 | Implement `load_documents()` | 0.5h | T-01 | ✅ Done |
| T-09 | Implement `chunk()` (regex split on POL-###) | 0.5h | T-08 | ✅ Done |
| T-10 | Verify chunk boundaries (19 policies) | 0.5h | T-09 | ✅ Done |
| T-11 | Initialize embedding model (all-MiniLM-L6-v2) | 0.5h | None | ✅ Done |
| T-12 | Implement `embed()` method | 0.5h | T-11, T-09 | ✅ Done |
| T-13 | Verify embeddings (384-dim, deterministic) | 0.5h | T-12 | ✅ Done |
| T-14 | Implement `retrieve()` (cosine similarity, top-3) | 1h | T-12 | ✅ Done |
| T-15 | Verify retrieval logic on 3 test questions | 1h | T-14 | ✅ Done |
| T-16 | Define conflict rules (POL-007 vs 015, POL-016) | 0.5h | T-01, T-14 | ✅ Done |
| T-17 | Implement `detect_conflicts()` | 1h | T-16 | ✅ Done |
| T-18 | Implement `answer_rulebased()` + `answer_openai()` | 2h | T-14, T-17 | ✅ Done |
| T-19 | Implement `answer()` orchestration + refusal logic | 1h | T-18 | ✅ Done |
| T-20 | Implement `run()` CLI loop | 1h | T-19 | ✅ Done |
| T-21 | Test all 15 questions, generate demo_transcript.md | 3h | T-20 | ✅ Done |
| T-22 | Create EVALUATION.md (14/15 framework, honest assessment) | 2h | T-21 | ✅ Done |
| T-23 | Create FINDINGS_SUMMARY.md (5 limitations) | 1h | T-22 | ✅ Done |
| T-24 | Create CLAUDE.md (system instructions) | 1h | T-01 | ✅ Done |
| T-25 | Create requirements.txt (dependencies) | 0.5h | None | ✅ Done |

---

## Task Dependencies

```
T-01 (Read handbook)
 ├─ T-02 (Chunking strategy)
 ├─ T-03 (Embedding model)
 ├─ T-04 (Threshold rationale)
 ├─ T-05 (README.md)
 ├─ T-06 (SPEC.md)
 ├─ T-07 (PLAN.md)
 ├─ T-16 (Define conflicts)
 └─ T-24 (CLAUDE.md)

T-01 → T-08 (load_documents)
    ├─ T-09 (chunk)
    │   ├─ T-10 (verify chunks)
    │   └─ T-12 (embed)
    │       ├─ T-13 (verify embeddings)
    │       ├─ T-14 (retrieve)
    │       │   ├─ T-15 (verify retrieval)
    │       │   ├─ T-16 (define conflicts)
    │       │   │   └─ T-17 (detect_conflicts)
    │       │   │       └─ T-18 (answer methods)
    │       │   │           └─ T-19 (answer orchestration)
    │       │   │               └─ T-20 (CLI)
    │       │   │                   └─ T-21 (test all 15)
    │       │   │                       └─ T-22 (EVALUATION.md)
    │       │   │                           └─ T-23 (FINDINGS_SUMMARY.md)
    │       │   └─ T-18, T-19, T-20, T-21 (parallel with evaluation)

T-11 (embedding model initialization) - parallel path
    └─ T-12 (embed)
```

---

## Effort Summary

| Phase | Task Count | Total Effort | Parallel Potential |
|-------|-----------|-------------|-------------------|
| Setup & Documentation | 7 | 10h | Low |
| Core Implementation | 13 | 8.5h | Medium (T-05-07 parallel, T-21-25 parallel) |
| Testing & Evaluation | 5 | 6h | Low |
| **Total** | **25** | **~25h** | **~15-18h with parallelization** |

---

## Blocking Dependencies

**Critical Path** (sequential, no parallelization possible):
1. T-01 (read handbook)
2. T-08 (load documents)
3. T-09 (chunk)
4. T-11 (init embedding model)
5. T-12 (embed)
6. T-14 (retrieve)
7. T-16 (define conflicts)
8. T-17 (detect conflicts)
9. T-18 (answer methods)
10. T-19 (answer orchestration)
11. T-20 (CLI)
12. T-21 (test all 15)

**Parallelizable** (can run alongside critical path):
- T-02 through T-07 (documentation)
- T-24, T-25 (CLAUDE.md, requirements.txt)
- T-22, T-23 (evaluation after T-21)

---

## Quality Gates

| Phase | Gate | Owner | Approval |
|-------|------|-------|----------|
| P1 | README, SPEC, PLAN drafted | Dev | Self |
| P2 | 19 policies loaded & verified | Dev | Self |
| P3 | 19 embeddings (384-dim, deterministic) | Dev | Self |
| P4 | Top-3 retrieval correct on 3 samples | Dev | Self |
| P5 | Conflicts detected + formatted | Dev | Self |
| P6 | Answer + citations on 5 samples | Dev | Self |
| P7 | All 15 questions tested, 14/15 verified | Dev + QA | User |
| Final | Documentation complete, EVALUATION.md honest (14/15) | Dev | User |

---

## Estimate vs Actual

(Post-implementation, update with actual hours)

| Task | Estimated | Actual | Variance | Notes |
|------|-----------|--------|----------|-------|
| T-01–T-07 | 10h | TBD | | Documentation |
| T-08–T-15 | 4.5h | TBD | | Core loading, chunking, embedding, retrieval |
| T-16–T-20 | 5h | TBD | | Conflict detection, answer generation |
| T-21–T-25 | 6.5h | TBD | | Testing, evaluation, final docs |
| **Total** | **26h** | **TBD** | | |

---

## Risk Register

| Risk | Probability | Impact | Mitigation | Owner |
|------|-------------|--------|-----------|-------|
| Embedding model download slow | Medium | Low | Pre-cache, document startup time | Dev |
| Conflict rules incomplete | Low | Medium | Manual review of handbook, hardcode explicit cases | Dev |
| Threshold (0.40) causes false refusals | Low | High | Tune on test set, verify all 15 ≥0.40 | Dev |
| OpenAI API fails | Medium | Low | Implement rule-based fallback (always available) | Dev |
| Reproducibility issues (random seeds) | Low | High | Avoid randomness, document determinism | Dev |

---

**Status**: Complete  
**Last Updated**: August 12, 2026  
**Owner**: AI Assistant
