from app.skills.base import BaseSkill
from app.agent.template_engine import render_note, merge_meeting
from app.services import obsidian_service as obsidian


class MeetingSkill(BaseSkill):
    name = "meeting"

    def can_handle(self, plan: dict) -> bool:
        return plan.get("note_type") == "meeting"

    def execute(self, plan: dict):
        fields = plan.get("fields", {}) or {}

        path, _ = render_note("Meeting", fields)

        try:
            fm = obsidian.read_note_frontmatter(path)
            content = obsidian.read_note_content(path)
            fields = merge_meeting(fm, content, fields)
        except Exception:
            pass

        path, content = render_note("Meeting", fields)
        result = obsidian.write_note(path, content, "overwrite")

        return {
            "success": True,
            "message": "Meeting processed successfully.",
            "changed_files": [path],
            "raw": result
        }
