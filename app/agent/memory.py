from app.services import obsidian_service as obsidian


def build_search_query(plan: dict, user_request: str) -> str:
    fields = plan.get("fields", {}) or {}

    candidates = [
        fields.get("name"),
        fields.get("company"),
        fields.get("topic"),
        plan.get("entity"),
        plan.get("title"),
        user_request,
    ]

    for c in candidates:
        if c and str(c).strip():
            return str(c).strip()

    return user_request


def gather_context(plan: dict, user_request: str, limit: int = 5):
    query = build_search_query(plan, user_request)

    context = {
        "query": query,
        "search_results": [],
        "notes": []
    }

    try:
        results = obsidian.search_notes(query, limit=limit)
        context["search_results"] = results
    except Exception as e:
        context["search_error"] = str(e)
        return context

    # mcpvault may return different JSON shapes; keep this defensive.
    possible_items = []
    if isinstance(results, list):
        possible_items = results
    elif isinstance(results, dict):
        for key in ["results", "matches", "notes", "files"]:
            if isinstance(results.get(key), list):
                possible_items = results.get(key)
                break

    for item in possible_items[:limit]:
        path = None

        if isinstance(item, str):
            path = item
        elif isinstance(item, dict):
            path = item.get("path") or item.get("file") or item.get("filename")

        if path:
            try:
                note = obsidian.read_note(path)
                context["notes"].append({
                    "path": path,
                    "note": note
                })
            except Exception:
                pass

    return context
