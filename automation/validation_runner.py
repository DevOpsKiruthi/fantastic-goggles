"""
Validation Runner - Executes validator scripts against student deployments
"""

import asyncio
import subprocess
import json
import os
from typing import Dict


class ValidationRunner:
    """Runs validation scripts"""
    
    def __init__(self):
        self.validator_dir = "./validator_workspace"
        os.makedirs(self.validator_dir, exist_ok=True)
    
    async def run(self, validator_code: str, resource_group: str) -> Dict:
        """
        Execute validation script
        
        Args:
            validator_code: JavaScript validation script
            resource_group: Student's resource group
            
        Returns:
            Validation results
        """
        
        print("🏃 Executing validation script...")
        
        result = {
            "success": False,
            "total_checks": 0,
            "passed_checks": 0,
            "failed_checks": [],
            "output": "",
            "error": ""
        }
        
        try:
            # Write validator file
            validator_file = os.path.join(self.validator_dir, f"validator_{resource_group}.js")
            with open(validator_file, 'w') as f:
                f.write(validator_code)
            
            # Create package.json if not exists
            package_json = os.path.join(self.validator_dir, "package.json")
            if not os.path.exists(package_json):
                package_data = {
                    "name": "azure-validator",
                    "version": "1.0.0",
                    "dependencies": {
                        "@azure/identity": "^4.0.0",
                        "@azure/arm-appservice": "^14.0.0",
                        "@azure/arm-storage": "^18.0.0",
                        "@azure/arm-eventhub": "^5.0.0",
                        "@azure/arm-keyvault": "^3.0.0",
                        "@azure/arm-compute": "^21.0.0",
                        "dotenv": "^16.0.0"
                    }
                }
                with open(package_json, 'w') as f:
                    json.dump(package_data, f, indent=2)
                
                # Install dependencies
                print("   📦 Installing npm dependencies...")
                subprocess.run(
                    ["npm", "install"],
                    cwd=self.validator_dir,
                    capture_output=True,
                    timeout=180
                )
            
            # Copy .env to validator workspace
            import shutil
            if os.path.exists('.env'):
                shutil.copy('.env', os.path.join(self.validator_dir, '.env'))
            
            # Run validator
            print("   ✅ Running validator...")
            validator_result = subprocess.run(
                ["node", f"validator_{resource_group}.js"],
                cwd=self.validator_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if validator_result.returncode == 0:
                try:
                    output_lines = validator_result.stdout.strip().split('\n')
                    json_output = None
                    
                    # Find JSON array in output
                    for line in output_lines:
                        line = line.strip()
                        if line.startswith('['):
                            json_output = json.loads(line)
                            break
                    
                    if json_output:
                        result["total_checks"] = len(json_output)
                        result["passed_checks"] = sum(1 for check in json_output if check.get('status'))
                        result["failed_checks"] = [
                            check for check in json_output if not check.get('status')
                        ]
                        result["success"] = len(result["failed_checks"]) == 0
                        result["output"] = validator_result.stdout
                        result["checks"] = json_output
                        
                        print(f"   ✅ Validation complete: {result['passed_checks']}/{result['total_checks']} passed")
                    else:
                        result["error"] = "Could not parse validator output"
                        result["output"] = validator_result.stdout
                        print(f"   ⚠️  Could not parse output")
                        
                except json.JSONDecodeError as e:
                    result["error"] = f"Invalid JSON output: {str(e)}"
                    result["output"] = validator_result.stdout
                    print(f"   ❌ JSON parse error: {e}")
            else:
                result["error"] = f"Validator execution failed: {validator_result.stderr}"
                print(f"   ❌ Execution failed")
            
            return result
            
        except subprocess.TimeoutExpired:
            result["error"] = "Validator execution timed out"
            print(f"   ❌ Timeout")
            return result
        except Exception as e:
            result["error"] = f"Validation error: {str(e)}"
            print(f"   ❌ Error: {e}")
            return result


async def test():
    """Test validation runner"""
    runner = ValidationRunner()
    
    # Simple test validator
    test_validator = """
const result = [
  { weightage: 50, name: "Test Check 1", status: true, error: "" },
  { weightage: 50, name: "Test Check 2", status: false, error: "Not configured" }
];

console.log(JSON.stringify(result));
"""
    
    result = await runner.run(test_validator, "test-rg")
    print(f"\nResult: {result}")


if __name__ == "__main__":
    asyncio.run(test())
