from app.skills.base import BaseSkill
from app.agent.template_engine import render_note, merge_company
from app.services import obsidian_service as obsidian


class CompanySkill(BaseSkill):
    name = "company"

    def can_handle(self, plan: dict) -> bool:
        return plan.get("note_type") == "company"

    def execute(self, plan: dict):
        fields = plan.get("fields", {}) or {}

        if not fields.get("name"):
            fields["name"] = fields.get("company") or plan.get("entity") or plan.get("title")

        path, _ = render_note("Company", fields)

        try:
            fm = obsidian.read_note_frontmatter(path)
            content = obsidian.read_note_content(path)
            fields = merge_company(fm, content, fields)
        except Exception:
            pass

        path, content = render_note("Company", fields)
        result = obsidian.write_note(path, content, "overwrite")

        return {
            "success": True,
            "message": "Company processed successfully.",
            "changed_files": [path],
            "raw": result
        }
