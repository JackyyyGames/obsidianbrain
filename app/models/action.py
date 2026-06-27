from dataclasses import dataclass, field
from typing import Any


@dataclass
class BrainAction:
    skill: str
    operation: str
    payload: dict[str, Any] = field(default_factory=dict)
    status: str = "pending"
    result: dict[str, Any] = field(default_factory=dict)
