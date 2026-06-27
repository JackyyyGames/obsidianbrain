from abc import ABC, abstractmethod


class BaseSkill(ABC):
    name = "base"

    @abstractmethod
    def can_handle(self, plan: dict) -> bool:
        pass

    @abstractmethod
    def execute(self, plan: dict):
        pass
