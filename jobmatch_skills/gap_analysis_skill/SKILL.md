---
name: gap_analysis_skill
description: Analyze gaps between a structured JD and resume using the match result. Use this after match scoring.
---

# Gap Analysis Skill

This skill analyzes the gap between a structured job description and a structured resume.

## When To Use

Use this skill after match scoring, when the system needs missing skills, project gaps, keyword gaps, rewrite priorities, action plans, and interview risks.

## Input

```json
{
  "jd": {},
  "resume": {},
  "match_result": {}
}
```

## Output

Returns main_gaps, skill_gaps, project_gaps, missing_keywords, resume_rewrite_priorities, action_plan, interview_risks, summary, and confidence.

## Implementation

```text
jobmatch_skills/gap_analysis_skill/skill.py
-> services/gap_service.py
-> chains/gap_analysis_chain.py
-> LLM structured output
```
