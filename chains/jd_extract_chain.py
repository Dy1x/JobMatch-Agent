"""JD extraction chain.

This module implements a formal LangChain extraction chain:
Prompt + DeepSeek chat model + Pydantic structured output.
"""

import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from schemas.jd_schema import JobDescription


JD_EXTRACT_SYSTEM_PROMPT = """You are a job description information extraction assistant.

Extract structured information from the user's job description.

Rules:
- Keep skill names concise, for example: Python, LangChain, RAG, FastAPI.
- Separate must-have skills and nice-to-have skills.
- If a field is not mentioned, use an empty string or empty list.
- Do not invent company, salary, location, education, or experience information.
- The output must match the provided schema.
"""


JD_EXTRACT_USER_PROMPT = """Extract structured JD information from the text below:

{jd_text}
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


def build_jd_extract_chain():
    """Build the LangChain structured extraction chain."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", JD_EXTRACT_SYSTEM_PROMPT),
            ("human", JD_EXTRACT_USER_PROMPT),
        ]
    )
    llm = build_deepseek_llm().with_structured_output(
        JobDescription,
        method="function_calling",
    )
    return prompt | llm


def extract_jd(text: str) -> JobDescription:
    """Extract structured JD information from raw JD text."""
    jd_text = text.strip()
    if not jd_text:
        raise ValueError("JD text cannot be empty.")

    chain = build_jd_extract_chain()
    return chain.invoke({"jd_text": jd_text})
