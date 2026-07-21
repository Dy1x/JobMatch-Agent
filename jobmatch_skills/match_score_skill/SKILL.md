---
name: match_score_skill
description: Score how well a structured resume matches a structured job description. Use this after JD and resume extraction.
---

# Match Score Skill

This skill compares a structured JD dictionary with a structured resume dictionary and returns match scoring results.

## When To Use

Use this skill after JD extraction and resume extraction, before gap analysis and resume rewriting.

## Input

```json
{
  "jd": {},
  "resume": {}
}
```

## Output

Returns overall_score, score_breakdown, matched_skills, missing_skills, evidence, strong_points, risk_points, summary, and confidence.

## Implementation

```text
jobmatch_skills/match_score_skill/skill.py
-> services/match_service.py
-> chains/match_score_chain.py
-> LLM structured output
```
