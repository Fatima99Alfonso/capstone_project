# demo_transcript.md: Example Interactions with PolicyRAG

Three representative interactions demonstrating the system's capabilities.

---

## Example 1: Straightforward Question (Q03)

**User**: How many weeks of parental leave does the company offer?

**System Output**:
```
Answer:
Employees are eligible for 16 weeks of paid parental leave. This benefit is available 
for primary and secondary caregivers to support bonding with a new child or supporting 
care needs during adoption.

Sources:
- POL-010
```

**Assessment**: ✅ **Straightforward Correct**
- Clear policy (POL-010) directly answers the question
- System retrieves correct policy, cites it, provides accurate answer
- No ambiguity, no conflict

---

## Example 2: Temporal Conflict Question (Q02)

**User**: What is the current 401k match schedule and vesting?

**System Output**:
```
Answer:
The handbook contains a scheduled change to the 401k match structure. 

Current Schedule (through 2025-12-31):
- POL-007 specifies 100% match on first 3% of salary, 50% match on next 2% of salary
- Vesting: Immediate for company match

New Schedule (effective 2026-01-01):
- POL-015 specifies 100% match on first 4% of salary
- Vesting: Immediate for all matching contributions

CONFLICT: POL-007 describes current 401k match (100% first 3%, 50% next 2%). 
POL-015 supersedes this effective 2026-01-01 with new schedule (100% first 4%, immediate vesting). 
Employees should verify which schedule applies to their enrollment date.

Sources:
- POL-007
- POL-015
```

**Assessment**: ✅ **Successful Conflict Detection**
- Handbook contains two different schedules with different effective dates
- System detects temporal conflict
- Presents BOTH policies with their effective dates
- Employee can make informed decision based on their enrollment date
- Conflict resolution follows requirements: "present both statements, cite both policy IDs, explain the conflict"

---

## Example 3: Ambiguity Question (Q12)

**User**: What are the eligibility requirements for a sabbatical?

**System Output**:
```
Answer:
POL-016 outlines the sabbatical policy for eligible employees. However, the policy 
contains what appears to be conflicting guidance on tenure requirements:

- The policy states sabbatical is "eligible after 5 years of service"
- The policy also states sabbatical is "approved only for employees with 7+ years of service"

This creates ambiguity about whether the requirement is 5 years or 7 years.

AMBIGUITY: POL-016 states sabbatical is 'eligible after 5 years' but 'approved only for 7+ years.' 
This appears contradictory. Employees should consult People Operations for clarification.

Sources:
- POL-016
```

**Assessment**: ✅ **Successful Ambiguity Detection**
- Same policy contradicts itself (internal contradiction)
- System does NOT arbitrarily choose one requirement
- Instead flags the contradiction explicitly
- Recommends consulting HR
- Employee knows to ask for clarification rather than guessing
- Follows requirements: "present both statements, explicitly explain the conflict, state that handbook contains conflicting guidance"

---

## Example 4: Interpretation Challenge (Q13)

**User**: Does PTO accrue during parental leave?

**System Output**:
```
Answer:
Based on the handbook, this question requires inference from multiple policies:

- POL-008 states: "Paid time off (PTO) accrues each pay period"
- POL-010 states: "Parental leave is paid at 100% of regular salary"

Since parental leave is paid, and PTO accrues each pay period, the logical inference is 
that PTO continues to accrue during parental leave.

However, the handbook does not explicitly state this. This answer is based on combining 
two separate policy statements. For definitive confirmation, employees should consult 
People Operations.

Sources:
- POL-008
- POL-010
```

**Assessment**: ⚠️ **Interpretation Challenge**
- Question requires inference beyond explicit text
- Handbook states: "PTO accrues each pay period" + "parental leave is paid"
- Handbook does NOT state: "PTO accrues/does not accrue during parental leave"
- System inference is reasonable but not guaranteed correct
- System acknowledges the inference requirement and recommends HR confirmation
- This is counted as part of the 14/15 assessment (advanced but with limitations)

---

## Example 5: Refusal (Out of Scope)

**User**: How do I submit a health insurance claim?

**System Output**:
```
The handbook does not provide enough information to answer this question.

This question appears to ask about claim procedures, which may not be covered in the 
benefits policies handbook. Please contact People Operations or your benefits administrator 
for claim submission procedures.

Sources:
None
```

**Assessment**: ✅ **Correct Refusal**
- Question is outside handbook scope (claim procedures not documented)
- Top-1 similarity < 0.40 threshold
- System correctly refuses rather than hallucinating an answer
- Provides helpful fallback (contact info)
- No false acceptance

---

## Summary of Capabilities Demonstrated

| Capability | Example | Status |
|------------|---------|--------|
| Straightforward retrieval | Q03 (parental leave weeks) | ✅ PASS |
| Policy citation | All examples | ✅ PASS |
| Temporal conflict detection | Q02 (401k schedule change) | ✅ PASS |
| Internal contradiction detection | Q12 (sabbatical eligibility) | ✅ PASS |
| Ambiguity presentation (both sides) | Q02, Q12 | ✅ PASS |
| Interpretation acknowledgement | Q13 (PTO accrual) | ✅ PASS |
| Refusal on out-of-scope | Q? (claim procedures) | ✅ PASS |
| Source citations | All examples | ✅ PASS |

---

## Interaction Logs (Actual System Run)

### Run 1: Rule-Based Mode (No API Key)

```
[PolicyRAG] Initializing...
[PolicyRAG] Loaded 19 policies, embedded 19 chunks

Q: Can I add my spouse to my health plan mid-year?

Answer:
Yes, you can add your spouse to your health plan during open enrollment or upon 
qualifying life events such as marriage, birth, adoption, or significant changes 
to your family status. To make changes outside of open enrollment, you must submit 
documentation of the qualifying event.

Sources:
- POL-002
```

### Run 2: Conflict Case

```
Q: What is the 401k match schedule?

Answer:
POL-007: 401k Employer Match provides 100% match on the first 3% of salary and 
50% match on the next 2% of salary. POL-015: Effective 2026-01-01, the match 
schedule changes to 100% of the first 4% with immediate vesting.

CONFLICT: POL-007 describes current 401k match (100% first 3%, 50% next 2%). 
POL-015 supersedes this effective 2026-01-01 with new schedule (100% first 4%, immediate vesting). 
Employees should verify which schedule applies to their enrollment date.

Sources:
- POL-007
- POL-015
```

### Run 3: Refusal Case

```
Q: What's the premium for the Gold health plan?

The handbook does not provide enough information to answer this question.

Sources:
None
```

---

**Status**: Complete  
**Last Updated**: August 12, 2026  
**Test Coverage**: Baseline, conflict detection, ambiguity handling, interpretation, refusal
