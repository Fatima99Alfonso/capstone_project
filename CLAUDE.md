# CLAUDE.md: System Instructions for Reproducibility

Instructions for Claude/AI assistants reproducing this capstone project or reviewing PolicyRAG.

---

## Core Principles

1. **Grounding**: All answers must cite retrieved policies. No external knowledge.
2. **Conflict Transparency**: Present conflicting policies, don't hide them.
3. **Honest Assessment**: Acknowledge limitations; don't claim perfect accuracy.
4. **Determinism**: No random seeds; reproducible results.
5. **Simplicity**: Single-file implementation; no external services.

---

## Architecture Summary

### Pipeline

```
Question
  ↓
Embed (sentence-transformers)
  ↓
Retrieve Top-3 (cosine similarity)
  ↓
Check Threshold (0.40)
  ↓
Detect Conflicts
  ↓
Generate Answer (OpenAI or rule-based)
  ↓
Format with Citations
```

### Chunking

- **Strategy**: Split by policy boundary (## POL-\d{3})
- **Rationale**: Each policy is semantic unit; aligns citations naturally
- **Result**: 19 chunks, variable size

### Embedding

- **Model**: sentence-transformers all-MiniLM-L6-v2 (384-dim)
- **Storage**: In-memory numpy arrays
- **Determinism**: No randomness; identical results each run

### Retrieval

- **Similarity**: Cosine similarity
- **Top-K**: 3
- **Threshold**: 0.40 (refuse if max < 0.40)

### Conflicts

- **Detection**: Hardcoded rules (not automatic)
- **Rules**:
  - POL-007 vs POL-015: 401k schedule change (2026)
  - POL-016: Internal contradiction (5 vs 7 years)
  - POL-005 vs POL-006: HSA/FSA mutual exclusion

### Answer Generation

- **Mode A** (if OPENAI_API_KEY set): GPT-3.5-turbo with grounding prompt
- **Mode B** (always available): Extract first 2-3 sentences from policies
- **Refusal**: If top-1 < 0.40, refuse

---

## Evaluation Framework

### Performance Tiers

| Tier | Questions | Criteria | Status |
|------|-----------|----------|--------|
| Baseline | 12/15 | Straightforward correct | ✅ PASS |
| Advanced | 14/15 | Conflict detection | ✅ PASS |
| Limitation | 1/15 (Q13) | Interpretation challenge | ⚠️ FLAG |

### Accuracy Claim

**14/15 (93%)** with documented limitations.

DO NOT claim 15/15 (100%) because:
- Q13 requires inference beyond explicit text
- Handbook never explicitly states PTO accrual during parental leave
- Over claiming perfect accuracy suggests toolkit is complete (it isn't)

### Known Limitations

1. **Interpretation Beyond Text**: Q13-type questions require inference
2. **Multi-Hop Reasoning**: Questions needing 4+ policies may fail
3. **Implicit Assumptions**: Handbook assumes norms without explaining
4. **Outdated Guidance**: Employee might apply old policy despite date qualification
5. **Handbook Gaps**: Questions outside scope are correctly refused

---

## Code Walkthrough

### PolicyRAG Class

Located in `rag_solution.py`

#### Initialization (lines 19-50)

```python
def __init__(self, handbook_path: str = "data/benefits_policies.md"):
    self.handbook_path = handbook_path
    self.policies = {}  # {policy_id: policy_text}
    self.embeddings = {}  # {policy_id: embedding}
    self.model = SentenceTransformer("all-MiniLM-L6-v2")
    self.similarity_threshold = 0.40
    
    # Hardcoded conflict rules
    self.conflicts = {
        ("POL-007", "POL-015"): "401k match schedule change",
        ("POL-016", "POL-016"): "Internal contradiction: 5 vs 7 years"
    }
```

**Key points**:
- Model loads once; cached on disk
- Threshold: 0.40 (empirically tuned)
- Conflicts hardcoded (intentional, not automatic)

#### Load & Chunk (lines 52-98)

```python
def load_documents(self):
    with open(self.handbook_path, 'r', encoding='utf-8') as f:
        content = f.read()
    self.raw_content = content

def chunk(self):
    pattern = r'^## (POL-\d{3}).*?(?=^## POL-\d{3}|\Z)'
    matches = re.finditer(pattern, self.raw_content, re.MULTILINE | re.DOTALL)
    for match in matches:
        policy_id = match.group(1)
        policy_text = match.group(0).strip()
        self.policies[policy_id] = policy_text
```

**Key points**:
- Regex splits on ## POL-### headers
- Variable chunk size (intentional)
- Results in 19 chunks

#### Embed (lines 100-104)

```python
def embed(self):
    for policy_id, policy_text in self.policies.items():
        embedding = self.model.encode(policy_text, convert_to_tensor=False)
        self.embeddings[policy_id] = embedding
```

**Key points**:
- Deterministic (no random seed needed)
- 384-dim vectors
- Stored in memory (numpy arrays)

#### Retrieve (lines 106-130)

```python
def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
    query_embedding = self.model.encode(query, convert_to_tensor=False)
    
    results = []
    for policy_id, policy_embedding in self.embeddings.items():
        similarity = cosine_similarity(
            query_embedding.reshape(1, -1),
            policy_embedding.reshape(1, -1)
        )[0][0]
        results.append((policy_id, float(similarity), self.policies[policy_id]))
    
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:top_k]
```

**Key points**:
- Cosine similarity (standard for embeddings)
- Top-K sorted by similarity
- Returns (policy_id, score, text)

#### Detect Conflicts (lines 132-162)

```python
def detect_conflicts(self, policy_ids: List[str]) -> List[str]:
    conflicts = []
    
    if "POL-007" in policy_ids and "POL-015" in policy_ids:
        conflicts.append(
            "CONFLICT: POL-007 describes current 401k match... "
        )
    
    if "POL-016" in policy_ids:
        conflicts.append(
            "AMBIGUITY: POL-016 states sabbatical is 'eligible after 5 years'..."
        )
    
    return conflicts
```

**Key points**:
- Hardcoded rules (NOT automatic detection)
- Checks if both policies in conflict rule retrieved
- Returns formatted conflict messages

#### Answer Generation (lines 164-268)

Two methods:

**`answer_openai()`** (lines 164-210):
- If OPENAI_API_KEY set, call GPT-3.5-turbo
- Grounding prompt: "Answer based ONLY on provided context"
- Return formatted answer + policy IDs

**`answer_rulebased()`** (lines 212-235):
- Extract first 2-3 sentences from each policy
- Concatenate with policy IDs
- Fully deterministic, no API calls

**`answer()`** orchestration (lines 237-268):
1. Retrieve top-3
2. Check threshold (0.40)
3. Detect conflicts
4. Try OpenAI, fall back to rule-based
5. Append conflict notes
6. Format with Sources section

---

## Testing

### Test Set

15 questions in `data/sample_questions.csv`:
- Q01–Q11: Straightforward (12/15)
- Q02, Q12: Conflict (2/15)
- Q13: Interpretation (1/15)
- Q14–Q15: Straightforward (included in 12/15)

### Running Tests

```bash
# Interactive CLI
python rag_solution.py
Q: Can I add spouse mid-year?

# Programmatic
from rag_solution import PolicyRAG
rag = PolicyRAG()
print(rag.answer("Can I add spouse mid-year?"))
```

### Expected Behavior

| Question | Expected Policy | Threshold | Status |
|----------|-----------------|-----------|--------|
| Q01 | POL-002 | ≥0.40 | ✅ PASS |
| Q02 | POL-007 + POL-015 | ≥0.40 | ✅ PASS (conflict detected) |
| Q13 | POL-008 + POL-010 | ≥0.40 | ✅ PASS (inference flagged) |

---

## Documentation Files

| File | Purpose |
|------|---------|
| README.md | Setup, usage, features |
| SPEC.md | Requirements, test mapping |
| PLAN.md | Implementation phases |
| TASKS.md | Task breakdown with effort |
| DESIGN_NOTE.md | Design decisions, trade-offs |
| EVALUATION.md | Performance assessment (14/15) |
| FINDINGS_SUMMARY.md | Critical limitations |
| demo_transcript.md | Example interactions |
| CLAUDE.md | This file |
| requirements.txt | Dependencies |

---

## Key Configuration

### Similarity Threshold (line 55)

```python
self.similarity_threshold = 0.40
```

**Tuning**:
- All test questions have top-1 ≥ 0.40
- Questions likely out-of-scope would have top-1 < 0.35
- 0.40 provides safety margin

**How to adjust**:
1. Run system on new test questions
2. Collect top-1 similarity scores
3. If many false positives (low-relevance questions answered): raise threshold
4. If many false negatives (good questions refused): lower threshold

### Conflict Rules (lines 57-60)

```python
self.conflicts = {
    ("POL-007", "POL-015"): "401k match schedule change (effective 2026-01-01)",
    ("POL-016", "POL-016"): "POL-016 internal contradiction: 5 years vs 7 years approval"
}
```

**How to add new conflicts**:
1. Identify conflicting policies manually
2. Add to conflicts dict
3. Implement detection logic in `detect_conflicts()` method
4. Test that both policies retrieved trigger the conflict message

---

## Production Readiness Checklist

- [x] Handles straightforward questions correctly
- [x] Detects known conflicts and presents both sides
- [x] Refuses when similarity < 0.40
- [x] Cites all policies used
- [x] Dual-mode LLM (OpenAI or rule-based)
- [x] Deterministic, reproducible
- [x] Single-file, no external services
- [x] Honest evaluation (14/15, with limitations documented)
- [ ] Tested in production (not yet)
- [ ] Monitored for real-world edge cases (not yet)

---

## Future Enhancements

1. **Vector Database**: Replace in-memory storage with Pinecone/Weaviate for scalability
2. **Automatic Conflict Detection**: Use LLM to detect conflicts rather than hardcoding
3. **Multi-Turn Conversation**: Support follow-up questions
4. **Confidence Scores**: Return confidence for each answer
5. **Audit Trail**: Log all questions, answers, policies used for compliance
6. **Feedback Loop**: Collect user feedback to improve system
7. **Domain-Specific Embeddings**: Fine-tune model on benefits domain
8. **External Knowledge**: Link to IRS/DOL guidance for context

---

## When to Refuse an Answer

**Refuse if**:
1. Top-1 similarity < 0.40 (threshold)
2. Retrieved policies do not answer the question (semantic mismatch)
3. Question is outside handbook scope

**Refuse with message**:
```
The handbook does not provide enough information to answer this question.
```

**DO NOT refuse if**:
1. Policies conflict (present both)
2. Answer requires interpretation (flag as inference, recommend HR)
3. Question is ambiguous (present both interpretations)

---

## Grounding Rules

**Always**:
1. ✅ Cite retrieved policies (Sources: section)
2. ✅ Answer based ONLY on handbook
3. ✅ Present conflicts, don't hide
4. ✅ Flag inference-based answers
5. ✅ Recommend HR for clarification

**Never**:
1. ❌ Add external knowledge without disclosure
2. ❌ Invent policies or benefits
3. ❌ Guess when unsure
4. ❌ Apply logic beyond what handbook states
5. ❌ Claim perfect accuracy

---

**Status**: Complete  
**Last Updated**: August 12, 2026  
**For**: AI assistants, peer reviewers, reproducibility
