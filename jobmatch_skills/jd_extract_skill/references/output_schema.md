# JD Extract Skill Output Schema

The skill returns a dictionary converted from `schemas.jd_schema.JobDescription`.

## Fields

| Field | Type | Description |
| --- | --- | --- |
| title | string | Job title, such as AI application developer. |
| company_name | string | Company name if mentioned in the JD. |
| location | string | Work location. |
| employment_type | string | Employment type, such as internship or full-time. |
| seniority_level | string | One of intern, junior, mid, senior, unknown. |
| salary | object | Salary information extracted from the JD. |
| responsibilities | list[string] | Main work responsibilities. |
| required_skills | list[string] | Must-have skills. |
| preferred_skills | list[string] | Nice-to-have skills. |
| experience_requirements | list[string] | Required experience or project background. |
| education_requirements | list[string] | Education, major, degree, or school requirements. |
| keywords | list[string] | Important keywords for matching. |
| summary | string | Brief summary of the job description. |
| confidence | float | Extraction confidence from 0 to 1. |