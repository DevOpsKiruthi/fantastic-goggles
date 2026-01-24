"""
Validator Generator - Generates JavaScript validation scripts
"""

import asyncio
from typing import Dict
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from config import Config
from database import Database


class ValidatorGenerator:
    """Generates JavaScript validation scripts"""
    
    def __init__(self):
        self.model_client = Config.get_model_client()
        self.db = Database()
    
    def _create_agent(self):
        """Create AI agent for validator generation"""
        return AssistantAgent(
            name="validator_generator",
            model_client=self.model_client,
            system_message="""Generate JavaScript validation script using Azure SDKs.

STRUCTURE:
```javascript
const { ClientSecretCredential } = require("@azure/identity");
const { APPROPRIATE_CLIENT } = require("@azure/arm-SERVICE");
require("dotenv").config();

const tenantId = process.env.tenantId;
const clientId = process.env.clientId;
const clientSecret = process.env.clientSecret;
const subscriptionId = process.env.subscriptionId;
const resourceGroupName = process.env.resourceGroupName;

// Expected values from specs
const expectedValue = "FROM_SPECS";

const result = [
  { weightage: EQUAL, name: "Check 1", status: false, error: "" },
  // ... more checks
];

const credential = new ClientSecretCredential(tenantId, clientId, clientSecret);
const client = new APPROPRIATE_CLIENT(credential, subscriptionId);

async function validate() {
  try {
    // Validation logic for each check
    // Set result[i].status = true on success
    // Set result[i].error on failure
  } catch (error) {
    result.forEach(r => { if (!r.error) r.error = error.message; });
  }
  return result;
}

(async () => {
  const output = await validate();
  console.log(output);
  return output;
})();
```

SDK MAPPING:
- Functions: @azure/arm-appservice (WebSiteManagementClient)
- EventHub: @azure/arm-eventhub (EventHubManagementClient)
- Storage: @azure/arm-storage (StorageManagementClient)
- KeyVault: @azure/arm-keyvault (KeyVaultManagementClient)
- VM: @azure/arm-compute (ComputeManagementClient)

Output ONLY JavaScript, no markdown."""
        )
    
    async def generate(self, specifications: Dict, service_type: str) -> str:
        """
        Generate validation script
        
        Args:
            specifications: Input specs
            service_type: Service type
            
        Returns:
            JavaScript validation script
        """
        
        print("🔧 Generating validation script...")
        
        template = self.db.get_template(service_type)
        
        agent = self._create_agent()
        
        prompt = f"""
Generate validation script for:

**Service Type:** {service_type}
**Specifications:** {specifications}

**Validation Checks Needed:**
{template['validation_checks'] if template else []}

Output complete, runnable JavaScript.
"""
        
        messages = [TextMessage(content=prompt, source="user")]
        response = await agent.on_messages(messages, cancellation_token=None)
        
        validator_text = response.chat_message.content
        validator_text = validator_text.replace("```javascript", "").replace("```js", "").replace("```", "").strip()
        
        print("✅ Validation script generated")
        
        return validator_text


async def test():
    """Test validator generator"""
    generator = ValidatorGenerator()
    
    specs = {"function_name": "CheckStock"}
    validator = await generator.generate(specs, "function")
    
    print("\n" + "="*80)
    print("Generated Validator:")
    print("="*80)
    print(validator[:500] + "...")


if __name__ == "__main__":
    asyncio.run(test())
