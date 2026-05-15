import re

SAFE_DEFAULT = "Individual Contributor"

def normalize(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9\s/&-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text

def result(level, confidence, reasoning, source):
    return {
        "level": level,
        "confidence": confidence,
        "reasoning": reasoning,
        "source": source,
    }

def classify_entity(entity, context=""):

    text = normalize(f"{entity} {context}")

    if any(k in text for k in ["ceo", "cto", "cfo", "cio", "coo", "chief"]):
        return result("C-Suite", 99, "Executive keyword detected", "Rules")

    if any(k in text for k in ["founder", "co-founder", "owner"]):
        return result("Owner/Founder", 98, "Founder keyword detected", "Rules")

    if any(k in text for k in ["vice president", "vp", "svp", "evp", "avp"]):
        return result("EVP/VP", 96, "VP keyword detected", "Rules")

    if "managing director" in text:
        return result("Managing Director", 99, "Managing Director keyword", "Rules")

    if "general manager" in text:
        return result("General Manager", 99, "General Manager keyword", "Rules")

    if "president" in text and "vice president" not in text:
        return result("President", 95, "President keyword", "Rules")

    if any(k in text for k in ["director", "head of", "regional head"]):
        return result("Director", 94, "Director keyword", "Rules")

    if any(k in text for k in ["manager", "team lead", "supervisor"]):
        return result("Manager", 92, "Manager keyword", "Rules")

    return result(
        SAFE_DEFAULT,
        80,
        "Safe fallback applied",
        "Fallback",
    )
