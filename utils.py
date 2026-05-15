from urllib.parse import urlparse, parse_qs, unquote

def extract_query(text):
    text = str(text).strip()

    if "google.com/search" not in text:
        return text

    try:
        parsed = urlparse(text)
        query = parse_qs(parsed.query).get("q", [""])[0]
        return unquote(query).strip()

    except Exception:
        return text
