from app.skills.base import BaseSkill
from app.agent.template_engine import render_note, merge_person
from app.services import obsidian_service as obsidian


class PersonSkill(BaseSkill):
    name = "person"

    def can_handle(self, plan: dict) -> bool:
        return plan.get("note_type") == "person"

    def execute(self, plan: dict):
        fields = plan.get("fields", {}) or {}
        path, _ = render_note("Person", fields)

        try:
            fm = obsidian.read_note_frontmatter(path)
            content = obsidian.read_note_content(path)
            fields = merge_person(fm, content, fields)
        except Exception:
            pass

        path, content = render_note("Person", fields)
        result = obsidian.write_note(path, content, "overwrite")

        return {
            "success": True,
            "message": "Person processed successfully.",
            "changed_files": [path],
            "raw": result
        }
