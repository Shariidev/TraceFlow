
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class ToolDefinition:
    name: str
    description: str
    function: Callable


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, ToolDefinition] = {}

    def register(
        self,
        name: str,
        description: str,
        function: Callable,
    ) -> None:

        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            function=function,
        )

    def get(self, name: str) -> ToolDefinition:

        if name not in self._tools:
            raise ValueError(f"Unknown tool: {name}")

        return self._tools[name]

    def list_tools(self) -> list[ToolDefinition]:
        return list(self._tools.values())

    def get_tool_names(self) -> set[str]:
        return set(self._tools.keys())

    def execute(
        self,
        name: str,
        inputs: dict[str, Any],
    ) -> Any:

        tool = self.get(name)

        return tool.function(**inputs)
