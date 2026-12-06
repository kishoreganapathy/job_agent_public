from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from .config import GROQ_MODEL


class MatchResult(BaseModel):
    is_real_job_posting: bool = Field(
        description="True only if this is an actual job posting, not a blog, list, or ad")
    title: str = Field(description="Job title")
    company: str = Field(description="Company name, or 'Unknown'")
    location: str = Field(description="Location or 'Remote', or 'Unknown'")
    score: int = Field(description="0-100 fit between the interests and the job")
    reason: str = Field(description="One or two sentences explaining the score")


SYSTEM = """You are a careful recruiter assistant.
You get the candidate's INTERESTS and the text of a web page. Decide:
1. Is the page a genuine, specific job posting?
2. How well does it fit the INTERESTS (0-100)? Check role, location, experience level,
   and anything listed under 'Avoid'. Penalise heavily for roles or places listed under 'Avoid'.
Be strict: score above 70 only for a strong match. Never invent details missing from the page."""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "INTERESTS:\n{interests}\n\nURL: {url}\n\nPAGE TEXT:\n{job_text}"),
])


def build_chain():
    llm = ChatGroq(model=GROQ_MODEL, temperature=0)
    return prompt | llm.with_structured_output(MatchResult)