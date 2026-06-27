from app.models.task import BrainTask
from app.actions.action_planner import plan_actions
from app.actions.action_executor import ActionExecutor
from app.brain.response import build_response


QUESTION_PREFIXES = (
    "what do you know",
    "what is",
    "who is",
    "show me",
    "find",
    "search",
    "tell me",
    "was weißt",
    "was weisst",
    "zeige",
    "suche",
    "wer ist",
)


class BrainOrchestrator:
    def __init__(self):
        self.executor = ActionExecutor()

    def _is_query(self, user_input: str) -> bool:
        text = user_input.strip().lower()
        return text.endswith("?") or any(text.startswith(p) for p in QUESTION_PREFIXES)

    def process(self, user_input: str):
        task = BrainTask(user_input=user_input)

        if self._is_query(user_input):
            actions = [{
                "skill": "query",
                "operation": "search",
                "payload": {"query": user_input}
            }]
        else:
            action_plan = plan_actions(user_input)
            actions = action_plan.get("actions", [])

        results = self.executor.execute_actions(actions)

        changed_files = []
        messages = []

        for item in results:
            result = item.get("result", {})
            changed_files.extend(result.get("changed_files", []))
            if result.get("message"):
                messages.append(result.get("message"))

        task.success = True
        task.message = "\n".join(messages) if messages else "Brain task completed."
        task.result = {
            "actions": results,
            "changed_files": changed_files
        }

        return build_response(task)
