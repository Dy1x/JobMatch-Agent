---
name: multi_job_rank_skill
description: Rank multiple analyzed job results and generate recommendation, application strategy, risk warning, and comparison report.
---

# Multi Job Rank Skill

This skill ranks multiple completed job analysis results for one resume.

## When To Use

Use this skill after every JD has completed JD extraction, match scoring, gap analysis, resume rewriting, hallucination checking, and report generation.

Do not use this skill to analyze a single raw JD. It expects already analyzed job result dictionaries.

## Input

```json
{
  "jobs": [],
  "use_llm_recommendation": true
}
```

## Output

Returns ranked jobs, comparison rows, LLM recommendation, application strategy, risk warning, and a Markdown comparison report.

## Implementation

```text
jobmatch_skills/multi_job_rank_skill/skill.py
-> services/multi_job_service.py
-> ranking rules + optional LLM recommendation
```
