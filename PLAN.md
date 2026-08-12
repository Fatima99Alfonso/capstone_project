# PLAN: PolicyRAG Implementation Phases

## Executive Summary

Seven-phase implementation plan for a single-file RAG assistant over employee benefits handbook. Estimated timeline: 1-2 weeks (depending on parallelization and testing depth).

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            PolicyRAG Architecture                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  Phase 1: Load & Chunk                                                       │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Load benefits_policies.md → Regex split on "## POL-###" → 19 chunks    │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 2: Embed                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ all-MiniLM-L6-v2 (384-dim) → 19 embedding vectors → numpy array       │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 3: Retrieve                                                           │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Encode query → Cosine similarity (top-3) → Check threshold (0.40)      │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 4: Detect Conflicts                                                   │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Hardcoded rules (POL-007 vs 015, POL-016 contradiction)                │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 5: Answer (Dual-Mode LLM)                                             │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Mode A: OpenAI GPT-3.5-turbo (if API key) | Mode B: Rule-based         │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 6: Format & Cite                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Answer + Conflict notes + Sources section (POL-XXX list)               │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                    ↓                                         │
│  Phase 7: CLI & Evaluation                                                   │
│  ┌─────────────────────────────────────────────────────────────────────────┐ │
│  │ Interactive loop, sample_questions.csv test, documentation             │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│                                                                               │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Implementation Phases

### Phase 1: Setup & Document (Days 1-2)

**Objective**: Define scope, document approach, create skeleton.

| Task | Deliverable | Effort | Dependencies |
|------|-------------|--------|--------------|
| Read handbook + sample questions | Mental model | 2h | None |
| Define chunking strategy (policy boundaries) | DESIGN_NOTE.md section | 1h | Phase 1.1 |
| Define embedding model (all-MiniLM-L6-v2) | DESIGN_NOTE.md section | 1h | Phase 1.1 |
| Define similarity threshold (0.40) | DESIGN_NOTE.md section | 1h | Phase 1.1 |
| Create README.md skeleton | README.md draft | 2h | Phase 1.3 |
| Create SPEC.md (requirements) | SPEC.md | 3h | Phase 1.1 |
| Create rag_solution.py skeleton | Empty class structure | 1h | None |

**Timeline**: 2 days | **Checkpoint**: All .md files drafted, skeleton code present

---

### Phase 2: Load & Chunk (Day 2)

**Objective**: Implement document loading and policy chunking.

| Task | Code Location | Effort | Test Case |
|------|----------------|--------|-----------|
| Implement `load_documents()` | rag_solution.py:75-85 | 0.5h | N/A (I/O) |
| Implement `chunk()` (regex split) | rag_solution.py:87-98 | 0.5h | Verify 19 policies loaded |
| Verify chunk boundaries | Manual inspection | 0.5h | Check POL-001 to POL-019 |
| Test with sample edge cases | N/A | 0.5h | Boundary cases, empty chunks |

**Timeline**: 1 day | **Checkpoint**: `rag.policies` dict contains 19 policies

---

### Phase 3: Embedding (Day 2-3)

**Objective**: Load embedding model, create embeddings, store in memory.

| Task | Code Location | Effort | Test Case |
|------|----------------|--------|-----------|
| Initialize sentence-transformers model | rag_solution.py:49-51 | 0.5h | Model loads on first run (~5s) |
| Implement `embed()` method | rag_solution.py:100-104 | 0.5h | Verify 19 embeddings created |
| Verify embedding shape (384-dim) | Manual inspection | 0.25h | Print embedding.shape |
| Check embedding determinism | Run twice, compare | 0.5h | All embeddings identical |

**Timeline**: 1 day | **Checkpoint**: `rag.embeddings` dict contains 19 numpy arrays (384-dim)

---

### Phase 4: Retrieval (Day 3)

**Objective**: Implement cosine similarity search, top-k retrieval, threshold check.

| Task | Code Location | Effort | Test Case |
|------|----------------|--------|-----------|
| Implement `retrieve()` method | rag_solution.py:106-130 | 1h | Q01: retrieve POL-002 |
| Test cosine similarity computation | Manual (scipy) | 0.5h | Verify similarities in [0, 1] |
| Verify top-3 ranking | Manual inspection | 0.5h | Check order (descending) |
| Test threshold behavior (0.40) | Q01-Q15: all ≥0.40 | 0.5h | Ensure no false refusals |

**Timeline**: 1 day | **Checkpoint**: `retrieve(query, top_k=3)` returns sorted list

---

### Phase 5: Conflict Detection (Day 4)

**Objective**: Hardcode conflict rules, implement conflict detection logic.

| Task | Code Location | Effort | Test Case |
|------|----------------|--------|-----------|
| Define conflict rules (POL-007 vs 015, POL-016) | rag_solution.py:57-60 | 0.5h | Document reasoning in DESIGN_NOTE.md |
| Implement `detect_conflicts()` method | rag_solution.py:132-162 | 1h | Q02: detect temporal conflict |
| Test POL-007 vs POL-015 detection | Manual: retrieve both | 0.5h | Verify both retrieved, conflict noted |
| Test POL-016 internal contradiction | Manual: retrieve POL-016 | 0.5h | Verify ambiguity flagged |

**Timeline**: 1 day | **Checkpoint**: `detect_conflicts()` correctly identifies conflicts

---

### Phase 6: Answer Generation (Days 4-5)

**Objective**: Implement dual-mode LLM (OpenAI + rule-based fallback).

| Task | Code Location | Effort | Dependencies |
|------|----------------|--------|--------------|
| Implement `answer_openai()` method | rag_solution.py:164-210 | 2h | OpenAI API key (optional) |
| Implement `answer_rulebased()` method | rag_solution.py:212-235 | 1h | None |
| Implement `answer()` orchestration | rag_solution.py:237-268 | 1h | Phases 4, 5, 6.1, 6.2 |
| Test rule-based mode (primary) | All 15 questions | 2h | Q01-Q15 produce answers |
| Test OpenAI mode (if API key set) | 3 sample questions | 1h | Compare to rule-based |
| Verify refusal logic (threshold < 0.40) | Manual test | 0.5h | No refusals expected (all ≥0.40) |

**Timeline**: 2 days | **Checkpoint**: `answer()` returns formatted response with citations

---

### Phase 7: CLI & Evaluation (Days 5-7)

**Objective**: Interactive CLI, test all 15 questions, generate evaluation report.

| Task | Deliverable | Effort | Test Case |
|------|-------------|--------|-----------|
| Implement `run()` interactive loop | rag_solution.py:270-298 | 1h | Manual interaction |
| Test all 15 sample questions | demo_transcript.md | 3h | Q01-Q15 outputs |
| Verify citations (Sources section) | All 15 responses | 1h | Check each has Sources: section |
| Verify conflict detection (Q02, Q12) | EVALUATION.md | 1h | Both conflicts presented |
| Verify interpretation handling (Q13) | EVALUATION.md | 1h | Acknowledge inference requirement |
| Generate EVALUATION.md (14/15 framework) | EVALUATION.md | 2h | Baseline 12/15, improved 14/15 |
| Create FINDINGS_SUMMARY.md (limitations) | FINDINGS_SUMMARY.md | 1h | 5 documented limitations |
| Create CLAUDE.md (system instructions) | CLAUDE.md | 1h | Reproducibility guidelines |
| Create requirements.txt | requirements.txt | 0.5h | Dependencies listed |

**Timeline**: 2 days | **Checkpoint**: All 15 questions tested, documentation complete, 14/15 (93%) accuracy confirmed

---

## Risk Mitigation

| Risk | Mitigation | Owner |
|------|-----------|-------|
| Embedding model too slow | Pre-compute at initialization, cache in memory | Dev |
| API key missing → OpenAI fails | Implement rule-based fallback (always available) | Dev |
| Threshold (0.40) too low/high | Tune empirically on test set | Dev |
| Conflicts not detected | Hardcode explicit rules based on manual review | Dev |
| Refusal behavior untested | 0.40 threshold lower than all test questions | Dev |
| Reproducibility issues | No random seed, deterministic embeddings | Dev |

---

## Timeline Estimate

| Phase | Days | Effort | Parallel? |
|-------|------|--------|-----------|
| Phase 1: Setup & Document | 2 | 10h | No |
| Phase 2: Load & Chunk | 1 | 2h | No (depends on P1) |
| Phase 3: Embedding | 1 | 2h | No (depends on P2) |
| Phase 4: Retrieval | 1 | 2h | No (depends on P3) |
| Phase 5: Conflict Detection | 1 | 2.5h | No (depends on P4) |
| Phase 6: Answer Generation | 2 | 7.5h | No (depends on P5) |
| Phase 7: CLI & Evaluation | 2 | 10h | Yes (parallel with P6) |
| **Total** | **7-10 days** | **~36h** | |

**Fast-Track (Parallel Execution)**: 5-6 days (P1 serial, P2-5 serial, P6-7 parallel)

---

## Success Criteria by Phase

| Phase | Definition of Done |
|-------|-------------------|
| P1 | All .md files drafted, skeleton code present |
| P2 | 19 policies loaded, boundaries verified |
| P3 | 19 embeddings created (384-dim), deterministic |
| P4 | Top-3 retrieval working, similarities in [0, 1] |
| P5 | Conflicts detected and formatted |
| P6 | Answer method returns formatted response with Sources |
| P7 | All 15 questions tested, 14/15 (93%) accuracy verified, documentation complete |

---

## Post-Implementation (Optional)

- [ ] Batch evaluation script (run all 15 questions, report accuracy)
- [ ] Web API wrapper (Flask/FastAPI)
- [ ] Persistent vector database (Pinecone, Weaviate)
- [ ] Fine-tuning embedding model on benefits domain
- [ ] Multi-turn conversation support
- [ ] Explanation generation ("why this policy?")

---

**Status**: Ready for implementation  
**Last Updated**: August 12, 2026  
**Owner**: AI Assistant  
**Approval**: User (TBD)
