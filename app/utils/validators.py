import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\d{10}$")


def valid_email(value: str) -> bool:
    return bool(EMAIL_RE.match(value or ""))


def valid_phone(value: str) -> bool:
    return bool(PHONE_RE.match(value or ""))


def password_strength_error(pw: str) -> str | None:
    if not pw or len(pw) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", pw):
        return "Password must contain an uppercase letter."
    if not re.search(r"[a-z]", pw):
        return "Password must contain a lowercase letter."
    if not re.search(r"\d", pw):
        return "Password must contain a digit."
    return None
