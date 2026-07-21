---
name: resume_rewrite_skill
description: Rewrite resume sections based on a structured JD, resume, match result, and gap analysis. Use this after gap analysis.
---

# Resume Rewrite Skill

This skill rewrites resume sections so they better align with the target JD.

## When To Use

Use this skill after gap analysis, when the system needs optimized skill sections, project descriptions, and summary text.

## Input

```json
{
  "jd": {},
  "resume": {},
  "match_result": {},
  "gap_analysis": {}
}
```

## Output

Returns rewritten skill section, project sections, summary section, do_not_overstate notes, summary, and confidence.

## Implementation

```text
jobmatch_skills/resume_rewrite_skill/skill.py
-> services/rewrite_service.py
-> chains/rewrite_chain.py
-> LLM structured output
```
