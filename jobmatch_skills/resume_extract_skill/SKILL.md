---
name: resume_extract_skill
description: Extract structured resume information from raw resume text or a local resume file. Use this skill before resume-JD matching.
---

# Resume Extract Skill

This skill converts resume text or a supported local resume file into a structured resume dictionary.

## When To Use

Use this skill when the system receives raw resume text or a local resume file path and downstream modules need structured candidate information.

Do not use this skill for JD parsing, match scoring, gap analysis, rewriting, or report generation.

## Inputs

Text input:

```json
{"resume_text": "Raw resume text"}
```

File input:

```json
{"file_path": "Local resume file path"}
```

## Output

Returns structured resume fields such as name, target_position, skills, projects, work_experience, education, keywords, summary, and confidence.

## Implementation

```text
jobmatch_skills/resume_extract_skill/skill.py
-> services/resume_service.py
-> chains/resume_extract_chain.py
-> LLM structured output
```
