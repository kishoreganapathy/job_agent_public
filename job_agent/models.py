from dataclasses import dataclass


@dataclass
class Job:
    title: str
    company: str
    url: str
    snippet: str
    source: str