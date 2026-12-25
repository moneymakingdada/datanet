import re

# Usual prefixes per network. Numbers can be ported, so a mismatch is a
# warning the customer can confirm, never a hard block.
PREFIXES = {
    "mtn": {"024", "025", "053", "054", "055", "059"},
    "telecel": {"020", "050"},
    "airteltigo": {"026", "027", "056", "057"},
}


def normalize_phone(raw: str) -> str:
    """Return a Ghana number as 0XXXXXXXXX, or raise ValueError."""
    digits = re.sub(r"[\s\-()]", "", raw or "")
    match = re.fullmatch(r"(?:\+233|233|0)([25][0-9]{8})", digits)
    if not match:
        raise ValueError("Enter a valid Ghana mobile number, e.g. 0241234567 or +233241234567.")
    return "0" + match.group(1)


def matches_network(phone: str, network_code: str) -> bool:
    prefixes = PREFIXES.get(network_code)
    return prefixes is None or phone[:3] in prefixes
