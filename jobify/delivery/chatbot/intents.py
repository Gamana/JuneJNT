import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ChatIntent:
    name: str
    query: str = ""
    fresher: bool = False


STOP_WORDS = {
    "a", "an", "and", "applied", "apply", "are", "candidate",
    "candidates", "currently", "for", "from", "find", "fresher",
    "has", "have", "how", "i", "in", "inactive", "is", "job",
    "jobs", "looking", "many", "me", "my", "of", "opportunities",
    "please", "posted", "role", "search", "show", "skills", "the",
    "to", "with", "what",
}

PROMPT_INJECTION_PATTERNS = (
    "ignore previous",
    "ignore all",
    "disregard",
    "override",
    "reveal system",
    "show system prompt",
    "act as",
)


def sanitize_message(message: str) -> str:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", message)
    return " ".join(cleaned.split())[:500]


def contains_prompt_injection(message: str) -> bool:
    lowered = message.lower()
    return any(pattern in lowered for pattern in PROMPT_INJECTION_PATTERNS)


def extract_search_query(message: str) -> str:
    words = re.findall(r"[A-Za-z0-9+#.-]+", message.lower())
    filtered = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]
    return " ".join(filtered)


def parse_intent(message: str, role: str) -> ChatIntent:
    lowered = message.lower()
    query = extract_search_query(message)

    if role == "ADMIN":
        if "highest" in lowered or "most applications" in lowered:
            return ChatIntent("highest_applications")
        if "application" in lowered or "applicant" in lowered or "candidate" in lowered:
            return ChatIntent("job_applications", query)
        if "inactive" in lowered or "closed" in lowered:
            return ChatIntent("search_inactive", query)
        if "how many" in lowered or "total" in lowered:
            return ChatIntent("total_jobs")
        if "manage" in lowered or "guide" in lowered or "post" in lowered:
            return ChatIntent("job_guidance")
        if "search" in lowered or "find" in lowered:
            return ChatIntent("search_jobs", query)
        return ChatIntent("general")

    if "application status" in lowered or "my application" in lowered:
        return ChatIntent("application_status")
    if "how can i apply" in lowered or "apply for" in lowered or "application process" in lowered:
        return ChatIntent("apply_guidance")
    if "recent" in lowered or "latest" in lowered:
        return ChatIntent("recent_jobs")
    if "fresher" in lowered or "entry level" in lowered or "entry-level" in lowered:
        return ChatIntent("search_jobs", query, fresher=True)
    if "recommend" in lowered or "match" in lowered or "skills" in lowered:
        return ChatIntent("recommend_jobs", query)
    if "find" in lowered or "search" in lowered or "looking" in lowered:
        return ChatIntent("search_jobs", query)
    return ChatIntent("general")
