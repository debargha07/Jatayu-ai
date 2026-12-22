from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    def __init__(self, agent_id: str, name: str, description: str):
        self.agent_id = agent_id
        self.name = name
        self.description = description

    @abstractmethod
    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent task and return structured output."""
        pass

