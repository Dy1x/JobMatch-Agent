---
name: report_generation_skill
description: Generate a Markdown analysis report from structured JD, resume, match, gap, rewrite, and hallucination check results.
---

# Report Generation Skill

This skill builds the final Markdown report for a complete JobMatch analysis.

## When To Use

Use this skill after match scoring, gap analysis, resume rewriting, and hallucination checking are complete.

## Input

```json
{
  "jd": {},
  "resume": {},
  "match_result": {},
  "gap_analysis": {},
  "rewrite_result": {},
  "hallucination_check": {}
}
```

## Output

Returns a dictionary:

```json
{"report": "Markdown report"}
```

## Implementation

```text
jobmatch_skills/report_generation_skill/skill.py
-> services/report_service.py
-> Markdown report
```
