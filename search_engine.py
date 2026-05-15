from duckduckgo_search import DDGS

def search_duckduckgo(query):

    entity = query
    snippet = ""

    try:
        with DDGS() as ddgs:

            results = list(
                ddgs.text(
                    query,
                    max_results=5
                )
            )

        if results:

            first = results[0]

            title = first.get("title", "")
            body = first.get("body", "")

            snippet = body

            if "|" in title:
                entity = title.split("|")[0].strip()

            elif "-" in title:
                entity = title.split("-")[0].strip()

            else:
                entity = title.strip()

    except Exception as e:
        snippet = str(e)

    return {
        "entity": entity,
        "snippet": snippet,
    }
