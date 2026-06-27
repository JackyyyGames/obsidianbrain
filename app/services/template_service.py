from app.services.obsidian_service import read_note


def get_template(name: str) -> str:
    path = f"Templates/{name}.md"
    try:
        return str(read_note(path))
    except Exception:
        return ""
