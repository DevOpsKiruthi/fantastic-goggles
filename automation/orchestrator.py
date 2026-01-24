"""
Orchestrator - Coordinates all generators with AI
"""

import asyncio
import json
from datetime import datetime
from config import Config
from database import Database
from question_generator import QuestionGenerator
from policy_generator import PolicyGenerator
from validator_generator import ValidatorGenerator


class Orchestrator:
    """Main orchestrator that coordinates all generators"""
    
    def __init__(self):
        self.db = Database()
        self.question_gen = QuestionGenerator()
        self.policy_gen = PolicyGenerator()
        self.validator_gen = ValidatorGenerator()
        Config.create_directories()
    
    def _detect_service_type(self, specs: dict) -> str:
        """Detect Azure service type from specifications"""
        specs_str = json.dumps(specs).lower()
        
        if "function" in specs_str or "runtime" in specs_str:
            return "function"
        elif "event hub" in specs_str or "eventhub" in specs_str or "partition" in specs_str:
            return "eventhub"
        elif "key vault" in specs_str or "kvlt" in specs_str:
            return "keyvault"
        elif "storage" in specs_str or "file share" in specs_str:
            return "storage"
        elif "vm" in specs_str or "virtual machine" in specs_str:
            return "vm"
        else:
            return "generic"
    
    async def generate_all(self, specifications: dict, project_name: str = None) -> dict:
        """
        Generate everything from minimal specifications
        
        Args:
            specifications: Dict with minimal specs from user
            project_name: Optional project name
            
        Returns:
            Dict with all generated content and file paths
        """
        
        if not project_name:
            project_name = f"project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print("="*80)
        print("🤖 COMPLETE AUTOMATION SYSTEM")
        print("="*80)
        print(f"📁 Project: {project_name}\n")
        
        # Step 1: Detect service type
        service_type = self._detect_service_type(specifications)
        print(f"🔍 Detected service type: {service_type.upper()}\n")
        
        # Step 2: Generate question description
        print("📝 Step 1/3: Generating question description...")
        question_description = await self.question_gen.generate(specifications, service_type)
        question_path = f"{Config.QUESTIONS_DIR}/{project_name}_question.txt"
        self._save_file(question_description, question_path)
        print(f"✅ Question saved: {question_path}\n")
        
        # Step 3: Generate Azure Policy
        print("📝 Step 2/3: Generating Azure Policy JSON...")
        policy_json = await self.policy_gen.generate(specifications, service_type)
        policy_path = f"{Config.POLICIES_DIR}/{project_name}_policy.json"
        self._save_file(policy_json, policy_path)
        print(f"✅ Policy saved: {policy_path}\n")
        
        # Step 4: Generate Validator Script
        print("📝 Step 3/3: Generating validation script...")
        validator_script = await self.validator_gen.generate(specifications, service_type)
        validator_path = f"{Config.VALIDATORS_DIR}/{project_name}_validator.js"
        self._save_file(validator_script, validator_path)
        
        # Create package.json
        package_json = self._create_package_json(project_name)
        package_path = f"{Config.VALIDATORS_DIR}/package.json"
        self._save_file(json.dumps(package_json, indent=2), package_path)
        
        print(f"✅ Validator saved: {validator_path}\n")
        
        # Step 5: Save to database
        result = {
            "project_name": project_name,
            "service_type": service_type,
            "input_specs": specifications,
            "question_description": question_description,
            "policy_json": policy_json,
            "validator_script": validator_script,
            "question_path": question_path,
            "policy_path": policy_path,
            "validator_path": validator_path,
            "created_at": datetime.now().isoformat()
        }
        
        self.db.save_generated_question(result)
        
        # Step 6: Print summary
        print("="*80)
        print("✅ GENERATION COMPLETE!")
        print("="*80)
        print(f"\n📦 Generated Files:")
        print(f"  1. Question:  {question_path}")
        print(f"  2. Policy:    {policy_path}")
        print(f"  3. Validator: {validator_path}")
        print(f"  4. Package:   {package_path}")
        print("\n🚀 Next Steps:")
        print(f"  1. Review files in generated_outputs/")
        print(f"  2. Deploy policy to Azure")
        print(f"  3. Students create deployments")
        print(f"  4. Run validator: cd {Config.VALIDATORS_DIR} && npm install && node {project_name}_validator.js")
        print("="*80)
        
        return result
    
    def _save_file(self, content: str, filepath: str):
        """Save content to file"""
        with open(filepath, 'w') as f:
            f.write(content)
    
    def _create_package_json(self, project_name: str) -> dict:
        """Create package.json for validator"""
        return {
            "name": f"{project_name}-validator",
            "version": "1.0.0",
            "description": f"Validator for {project_name}",
            "main": f"{project_name}_validator.js",
            "scripts": {
                "start": f"node {project_name}_validator.js"
            },
            "dependencies": {
                "@azure/identity": "^3.3.0",
                "@azure/arm-appservice": "^13.0.0",
                "@azure/arm-eventhub": "^5.1.0",
                "@azure/arm-network": "^32.0.0",
                "@azure/arm-storage": "^18.1.0",
                "@azure/arm-keyvault": "^3.0.0",
                "@azure/arm-compute": "^21.0.0",
                "axios": "^1.6.0",
                "dotenv": "^16.3.1"
            }
        }


async def test():
    """Test complete orchestrator"""
    orchestrator = Orchestrator()
    
    # Example 1: Function App
    print("\n🎯 Example 1: Azure Function App\n")
    function_specs = {
        "service": "Azure Function App",
        "function_app_name": "<Resource Group>-inventory",
        "location": "East US",
        "runtime": ".NET 8 in-process Model",
        "function_name": "CheckStock",
        "query_parameter": "sku",
        "test_value": "LAPTOP2024",
        "expected_response": "Product LAPTOP2024 is in stock. Available quantity: 150 units."
    }
    
    result1 = await orchestrator.generate_all(function_specs, "inventory_function")
    
    # Example 2: Event Hub
    print("\n\n🎯 Example 2: Event Hub\n")
    eventhub_specs = {
        "service": "Event Hub",
        "namespace_name": "<RG>IoTTelemetryHub",
        "tier": "Standard",
        "event_hub_name": "SensorDataStream",
        "partition_count": 4,
        "retention_days": 3,
        "consumer_group": "analytics_processor",
        "vnet_name": "IoTVNet",
        "address_space": "10.5.0.0/16"
    }
    
    result2 = await orchestrator.generate_all(eventhub_specs, "iot_telemetry")
    
    print("\n\n✅ All examples complete!")
    print(f"Check generated_outputs/ for all files")


if __name__ == "__main__":
    asyncio.run(test())
