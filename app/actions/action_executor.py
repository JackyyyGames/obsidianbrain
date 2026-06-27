from app.skills.router import SkillRouter


class ActionExecutor:
    def __init__(self):
        self.router = SkillRouter()

    def execute_action(self, action: dict):
        skill = action.get("skill")
        operation = action.get("operation")
        payload = action.get("payload", {}) or {}

        plan = {
            "note_type": skill,
            "operation": operation,
            "entity": payload.get("name") or payload.get("company") or payload.get("query") or "",
            "title": payload.get("topic") or "",
            "fields": payload,
            "search_query": payload.get("query") or payload.get("name") or payload.get("company") or "",
            "reason": "action engine"
        }

        if skill == "query":
            plan["note_type"] = "query"
            plan["operation"] = "search"

        return self.router.execute(plan)

    def execute_actions(self, actions: list[dict]):
        results = []

        for action in actions:
            result = self.execute_action(action)
            results.append({
                "action": action,
                "result": result
            })

        return results
