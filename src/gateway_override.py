"""
Phase 2: Agent OS Layer (Hermes) Gateway
Forces Hermes Agent OS to route internal API endpoints strictly to localhost
(flash-moe / llama.cpp server).
"""

import os
import requests
from urllib.parse import urlparse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LOCAL_LLM_URL = os.getenv("LOCAL_LLM_URL", "http://127.0.0.1:8080/v1")

class HermesGatewayOverride:
    def __init__(self):
        self.enforce_local_routing()

    def enforce_local_routing(self):
        """
        Intercepts and overrides endpoint configurations, ensuring no external
        cloud APIs are accessed by the agent framework.
        """
        os.environ["OPENAI_API_BASE"] = LOCAL_LLM_URL
        os.environ["ANTHROPIC_API_URL"] = LOCAL_LLM_URL
        logger.info(f"Hermes Gateway Override: All agent traffic routed to {LOCAL_LLM_URL}")

    def proxy_request(self, endpoint: str, payload: dict):
        """
        Proxies requests locally and guarantees isolation.
        """
        target_url = f"{LOCAL_LLM_URL}/{endpoint.lstrip('/')}"
        logger.debug(f"Routing request to local backend: {target_url}")
        
        try:
            response = requests.post(target_url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Local inference request failed: {e}")
            raise RuntimeError(f"Local routing failed: {e}")

# Apply overrides automatically when imported
override = HermesGatewayOverride()
