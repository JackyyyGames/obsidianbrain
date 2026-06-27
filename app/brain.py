from app.brain.orchestrator import BrainOrchestrator


_orchestrator = BrainOrchestrator()


def process(user_request: str):
    return _orchestrator.process(user_request)
