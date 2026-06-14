from dataclasses import dataclass
import re

from .schemas import JobAnalysisRequest


PUBLIC_EMAIL_DOMAINS = {
    "aol.com",
    "gmail.com",
    "hotmail.com",
    "icloud.com",
    "live.com",
    "mail.com",
    "outlook.com",
    "proton.me",
    "protonmail.com",
    "rediffmail.com",
    "yahoo.com",
    "yandex.com",
    "zoho.com",
}

SCAM_PATTERNS: tuple[tuple[re.Pattern[str], str, int], ...] = (
    (re.compile(r"\b(easy money|quick cash|fast cash)\b", re.I), "Easy money phrase detected", 18),
    (re.compile(r"\b(deposit fee|registration fee|processing fee|security deposit)\b", re.I), "Upfront payment request detected", 28),
    (re.compile(r"\bguaranteed income\b", re.I), "Guaranteed income phrase detected", 20),
    (re.compile(r"\b(whatsapp|telegram)\s*(text|message|chat)?\b", re.I), "Off-platform messaging request detected", 16),
    (re.compile(r"\b(no interview|without interview|direct joining)\b", re.I), "No-interview hiring claim detected", 22),
    (re.compile(r"\b(work from home.{0,40}(earn|income)|earn.{0,40}from home)\b", re.I), "Suspicious remote-income wording detected", 12),
    (re.compile(r"\b(send|share).{0,30}(bank|account|upi|ssn|passport)\b", re.I), "Sensitive information request detected", 30),
)


@dataclass(frozen=True)
class HeuristicResult:
    flags: list[str]
    penalty: int


def evaluate_rules(payload: JobAnalysisRequest) -> HeuristicResult:
    flags: list[str] = []
    penalty = 0
    searchable_text = " ".join(
        value for value in (payload.title, payload.description, payload.company, payload.email) if value
    )

    email_domain = extract_email_domain(payload.email, searchable_text)
    if email_domain in PUBLIC_EMAIL_DOMAINS:
        flags.append("Public email domain detected")
        penalty += 24

    for pattern, flag, weight in SCAM_PATTERNS:
        if pattern.search(searchable_text):
            flags.append(flag)
            penalty += weight

    if payload.company and payload.email and email_domain and not company_matches_domain(payload.company, email_domain):
        flags.append("Company name does not align with email domain")
        penalty += 10

    return HeuristicResult(flags=dedupe(flags), penalty=min(penalty, 100))


def extract_email_domain(email: str | None, fallback_text: str) -> str | None:
    candidate = email or ""
    match = re.search(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", candidate, re.I)
    if not match:
        match = re.search(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", fallback_text, re.I)
    return match.group(1).lower() if match else None


def company_matches_domain(company: str, domain: str) -> bool:
    domain_root = domain.split(".")[0].lower()
    company_tokens = re.findall(r"[a-z0-9]+", company.lower())
    return any(token in domain_root or domain_root in token for token in company_tokens if len(token) >= 3)


def dedupe(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))
