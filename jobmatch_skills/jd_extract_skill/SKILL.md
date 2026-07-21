---
name: jd_extract_skill
description: Extract structured job information from raw job description text. Use this skill before resume matching, gap analysis, resume rewriting, or report generation.
---

# JD Extract Skill

This skill extracts structured job information from a raw job description text.

## When To Use

Use this skill when:

- The user provides a raw job description text.
- The system needs structured JD fields before resume matching.
- A downstream module needs JD data for match scoring, gap analysis, resume rewriting, or report generation.

Do not use this skill when:

- The task is to parse a resume.
- The task is to score resume-JD matching.
- The task is to rewrite resume content.
- The task is to generate the final report.

## Input

```json
{
  "jd_text": "Raw job description text"
}
```

## Output

The skill returns a structured JD dictionary with these main fields:

- title
- company_name
- location
- employment_type
- seniority_level
- salary
- responsibilities
- required_skills
- preferred_skills
- experience_requirements
- education_requirements
- keywords
- summary
- confidence

## Implementation

This skill reuses the existing JobMatch-Agent JD parsing service.

Internal flow:

```text
jobmatch_skills/jd_extract_skill/skill.py
-> services/jd_service.py
-> chains/jd_extract_chain.py
-> LLM structured output
```

Python entrypoint:

```python
from jobmatch_skills.jd_extract_skill.skill import run

result = run(jd_text)
```

## Notes

- This skill only extracts JD information.
- It does not parse resumes, score matching, rewrite resumes, or generate reports.
- The output should be used as structured JD data for downstream modules.
