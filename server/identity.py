"""Who is calling.

This is the one file you must replace. The demo accepts fixed bearer tokens from the environment so
that it runs on a laptop with nothing else installed. In production, verify a token issued by your
identity provider (OIDC: check the signature, issuer, audience and expiry) and return the e-mail
from a claim your provider verifies. Never take the caller's identity from something the caller
types: an argument, a header they set, a field in the request body.
"""
from . import config


def verify(headers: dict[str, str]) -> str | None:
    """The caller's e-mail, or None when the request carries no valid credential."""
    auth = headers.get("authorization", "")
    if not auth.lower().startswith("bearer "):
        return None
    return config.DEV_TOKENS.get(auth[7:].strip())


def allowed(email: str) -> bool:
    """Authentication says who it is; this says whether they may call. Keep the two apart."""
    return email.lower().endswith("@" + config.EMAIL_DOMAIN.lower())
