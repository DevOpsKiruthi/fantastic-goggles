"""
Spec Generator - Converts natural language to structured specifications
"""

import asyncio
import os
from typing import Dict
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from config import Config
from dotenv import load_dotenv

load_dotenv()


class SpecGenerator:
    """Generates structured specifications from natural language"""
    
    def __init__(self):
        self.model_client = Config.get_model_client()
        self.default_rg = os.getenv("RESOURCE_GROUP_NAME", "DspyRG")
        self.default_location = os.getenv("AZURE_LOCATION", "westus")
    
    def _create_agent(self):
        """Create AI agent for spec generation"""
        return AssistantAgent(
            name="spec_generator",
            model_client=self.model_client,
            system_message=f"""You are a specification generator for Azure resources.

Convert user requests into structured JSON specifications.

IMPORTANT: 
- Always use resource_group: "{self.default_rg}"
- Always use location: "{self.default_location}"

Output format:
{{
  "service_type": "function|storage|eventhub|keyvault|vm",
  "parameters": {{
    "resource_group": "{self.default_rg}",
    "location": "{self.default_location}",
    ... service-specific parameters
  }}
}}

Service-specific parameters:

FUNCTION:
{{
  "function_name": "name",
  "runtime": "python|node|dotnet",
  "runtime_version": "3.9",
  "resource_group": "{self.default_rg}",
  "location": "{self.default_location}"
}}

STORAGE:
{{
  "storage_name": "name",
  "tier": "Hot|Cool",
  "replication": "LRS|GRS",
  "resource_group": "{self.default_rg}",
  "location": "{self.default_location}"
}}

EVENTHUB:
{{
  "eventhub_name": "name",
  "namespace_name": "namespace",
  "partition_count": 2,
  "message_retention": 1,
  "resource_group": "{self.default_rg}",
  "location": "{self.default_location}"
}}

Output ONLY valid JSON, no markdown or explanation."""
        )
    
    async def generate(self, user_request: str) -> Dict:
        """
        Generate specifications from user request
        
        Args:
            user_request: Natural language request
            
        Returns:
            Structured specifications dictionary
        """
        
        print(f"📝 Processing request: {user_request}")
        
        agent = self._create_agent()
        
        messages = [TextMessage(content=user_request, source="user")]
        response = await agent.on_messages(messages, cancellation_token=None)
        
        spec_text = response.chat_message.content
        
        # Clean up response
        spec_text = spec_text.replace("```json", "").replace("```", "").strip()
        
        # Parse JSON
        import json
        specs = json.loads(spec_text)
        
        # Ensure resource_group and location are set correctly
        if "parameters" in specs:
            specs["parameters"]["resource_group"] = self.default_rg
            specs["parameters"]["location"] = self.default_location
        
        print(f"✅ Generated specs for service type: {specs.get('service_type')}")
        print(f"✅ Using resource group: {specs['parameters'].get('resource_group')}")
        print(f"✅ Using location: {specs['parameters'].get('location')}")
        
        return specs


async def test():
    """Test spec generator"""
    generator = SpecGenerator()
    
    test_requests = [
        "Create an Azure Function named ProcessOrders with Python 3.9",
    ]
    
    for request in test_requests:
        print("\n" + "="*60)
        specs = await generator.generate(request)
        print(f"Request: {request}")
        print(f"Specs: {specs}")


if __name__ == "__main__":
    asyncio.run(test())
