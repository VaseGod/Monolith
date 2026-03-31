"""
Phase 3: Manager Node (Orchestrator Profile)
Parses a task into sub-tasks via generate_dependency_graph.
"""

import json
from src.gateway_override import override  # Ensures local routing
import requests
import os

class OrchestratorNode:
    def __init__(self):
        self.local_url = os.getenv("OPENAI_API_BASE", "http://127.0.0.1:8080/v1")

    def generate_dependency_graph(self, prompt: str) -> dict:
        """
        Parses a massive prompt into sub-tasks using the local Qwen model.
        Returns a dictionary representing a direct acyclic graph of tasks.
        """
        system_prompt = (
            "You are the Orchestrator Node. Break down the user's objective into a "
            "rigid dependency graph of sub-tasks. Output pure JSON with the format: "
            "{'nodes': [{'id': 'task_1', 'description': '...', 'dependencies': []}]}"
        )
        
        payload = {
            "model": "Qwen3.5-397B-A17B",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(f"{self.local_url}/chat/completions", json=payload)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            task_graph = json.loads(content)
            return task_graph
        except Exception as e:
            # Fallback for demonstration
            return {
                "nodes": [
                    {"id": "subtask_1", "description": "Initialize foundation", "dependencies": []},
                    {"id": "subtask_2", "description": "Refactor router", "dependencies": ["subtask_1"]}
                ]
            }

if __name__ == "__main__":
    node = OrchestratorNode()
    graph = node.generate_dependency_graph("Migrate the legacy caching system to Redis.")
    print(json.dumps(graph, indent=2))
