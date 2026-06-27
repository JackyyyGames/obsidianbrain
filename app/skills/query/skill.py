from app.skills.base import BaseSkill
from app.services import obsidian_service as obsidian


class QuerySkill(BaseSkill):
    name = "query"

    def can_handle(self, plan: dict) -> bool:
        operation = plan.get("operation")
        return operation in {"search", "read", "none"} or plan.get("note_type") in {"unknown", "query"}

    def execute(self, plan: dict):
        query = (
            plan.get("search_query")
            or plan.get("entity")
            or plan.get("title")
            or (plan.get("fields", {}) or {}).get("name")
            or ""
        )

        if not query:
            return {
                "success": False,
                "message": "No search query provided.",
                "changed_files": []
            }

        results = obsidian.search_notes(query, limit=5)

        notes = []
        if isinstance(results, list):
            for item in results[:3]:
                path = item.get("p") if isinstance(item, dict) else None
                if path:
                    try:
                        note = obsidian.read_note(path)
                        notes.append({
                            "path": path,
                            "frontmatter": note.get("fm", {}) if isinstance(note, dict) else {},
                            "content": note.get("content", "") if isinstance(note, dict) else str(note)
                        })
                    except Exception as e:
                        notes.append({
                            "path": path,
                            "error": str(e)
                        })

        summary_parts = []
        for note in notes:
            fm = note.get("frontmatter", {})
            content = note.get("content", "")

            name = fm.get("name") or note.get("path")
            company = fm.get("company", "")
            summary_parts.append(f"Found {name} in {note.get('path')}.")

            if company:
                summary_parts.append(f"Company: {company}")

            for line in content.splitlines():
                line_clean = line.strip()
                if line_clean.lower().startswith("- phone:"):
                    summary_parts.append(line_clean.replace("- ", ""))
                if line_clean.lower().startswith("- email:"):
                    summary_parts.append(line_clean.replace("- ", ""))
                if "## Position" in line_clean:
                    pass

        return {
            "success": True,
            "message": "\n".join(summary_parts) if summary_parts else f"No detailed note found for: {query}",
            "changed_files": [],
            "results": results,
            "notes": notes
        }
