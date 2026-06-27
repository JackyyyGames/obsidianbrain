from dataclasses import dataclass, field
from typing import Any


@dataclass
class BrainTask:
    user_input: str
    intent: str = ""
    note_type: str = ""
    operation: str = ""
    entities: dict[str, Any] = field(default_factory=dict)
    fields: dict[str, Any] = field(default_factory=dict)
    context: dict[str, Any] = field(default_factory=dict)
    actions: list[dict[str, Any]] = field(default_factory=list)
    result: dict[str, Any] = field(default_factory=dict)
    success: bool = False
    message: str = ""
