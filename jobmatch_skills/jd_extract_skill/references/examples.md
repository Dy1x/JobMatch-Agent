# JD Extract Skill Examples

## Python Usage

```python
from jobmatch_skills.jd_extract_skill import run

jd_text = """
岗位：AI应用开发实习生
职责：参与 Agent 应用开发、接口联调和数据处理。
要求：熟悉 Python、LangChain、FastAPI、MySQL。
"""

result = run(jd_text)
print(result)
{
  "title": "AI应用开发实习生",
  "company_name": "",
  "location": "",
  "employment_type": "internship",
  "seniority_level": "intern",
  "salary": {
    "raw_text": "",
    "min_salary": null,
    "max_salary": null,
    "salary_unit": ""
  },
  "responsibilities": [
    "参与 Agent 应用开发",
    "参与接口联调和数据处理"
  ],
  "required_skills": [
    "Python",
    "LangChain",
    "FastAPI",
    "MySQL"
  ],
  "preferred_skills": [],
  "experience_requirements": [],
  "education_requirements": [],
  "keywords": [
    "AI应用开发",
    "Agent",
    "Python",
    "LangChain",
    "FastAPI",
    "MySQL"
  ],
  "summary": "该岗位面向 AI 应用开发实习生，要求熟悉 Python、LangChain、FastAPI 和 MySQL。",
  "confidence": 0.9
}