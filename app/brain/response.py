def build_response(task):
    return {
        "success": task.success,
        "message": task.message,
        "intent": task.intent,
        "note_type": task.note_type,
        "operation": task.operation,
        "result": task.result,
        "changed_files": task.result.get("changed_files", []) if isinstance(task.result, dict) else [],
    }
