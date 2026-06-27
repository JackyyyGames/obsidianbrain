from app.skills.query.skill import QuerySkill
from app.skills.person.skill import PersonSkill
from app.skills.company.skill import CompanySkill
from app.skills.meeting.skill import MeetingSkill


class SkillRouter:
    def __init__(self):
        self.skills = [
            QuerySkill(),
            PersonSkill(),
            CompanySkill(),
            MeetingSkill(),
        ]

    def execute(self, plan: dict):
        for skill in self.skills:
            if skill.can_handle(plan):
                return skill.execute(plan)

        return {
            "success": False,
            "message": f"No skill found for note_type: {plan.get('note_type')}",
            "changed_files": []
        }
