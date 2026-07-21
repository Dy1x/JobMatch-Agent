---
name: hallucination_check_skill
description: Check whether rewritten resume content contains unsupported claims. Use this after resume rewriting and before final report generation.
---

# Hallucination Check Skill

This skill checks rewritten resume content for unsupported skills, unsupported metrics, fictional experiences, and overstated responsibilities.

## When To Use

Use this skill after resume rewriting, before showing rewritten content to the user or generating the final report.

## Input

```json
{
  "resume": {},
  "rewrite_result": {}
}
```

## Output

Returns has_risk, safe_to_use, risk_items, checked_claims, summary, and confidence.

## Implementation

```text
jobmatch_skills/hallucination_check_skill/skill.py
-> services/hallucination_service.py
-> rule checks + optional LLM check
```
