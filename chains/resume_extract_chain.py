"""Resume extraction chain.

This module implements a formal LangChain extraction chain:
Prompt + DeepSeek chat model + Pydantic structured output.
"""

import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from schemas.resume_schema import ResumeProfile


RESUME_EXTRACT_SYSTEM_PROMPT = """You are a resume information extraction assistant.

Extract structured information from the user's resume.

Rules:
- Keep skill names concise, for example: Python, LangChain, RAG, FastAPI.
- Preserve project names, responsibilities, and measurable achievements when available.
- Separate education, project experience, and work or internship experience.
- If a field is not mentioned, use an empty string or empty list.
- Do not invent school, company, skill, certificate, or award information.
- The output must match the provided schema.
"""


RESUME_EXTRACT_USER_PROMPT = """Extract structured resume information from the text below:

{resume_text}
"""


def build_deepseek_llm() -> ChatOpenAI:
    """Build the DeepSeek chat model through the OpenAI-compatible API."""
    load_dotenv()

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is not configured. Please set it in .env.")

    return ChatOpenAI(
        model=os.getenv("MODEL_NAME", "deepseek-chat"),
        api_key=api_key,
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        temperature=0,
    )


def build_resume_extract_chain():
    """Build the LangChain structured resume extraction chain."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", RESUME_EXTRACT_SYSTEM_PROMPT),
            ("human", RESUME_EXTRACT_USER_PROMPT),
        ]
    )
    llm = build_deepseek_llm().with_structured_output(
        ResumeProfile,
        method="function_calling",
    )
    return prompt | llm


def extract_resume(text: str) -> ResumeProfile:
    """Extract structured resume information from raw resume text."""
    resume_text = text.strip()
    if not resume_text:
        raise ValueError("Resume text cannot be empty.")

    chain = build_resume_extract_chain()
    return chain.invoke({"resume_text": resume_text})
