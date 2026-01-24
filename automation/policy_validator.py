"""
Policy Validator - Validates Azure Policy JSON
"""

import json
import os


class PolicyValidator:
    """Validates Azure Policy JSON format"""
    
    def __init__(self, policy_path: str = None):
        """Initialize validator with optional policy path"""
        self.policy = None
        
        if policy_path and os.path.exists(policy_path):
            try:
                with open(policy_path, 'r') as f:
                    content = f.read().strip()
                    # Try to parse JSON
                    self.policy = json.loads(content)
                print(f"✅ Loaded policy from {policy_path}")
            except json.JSONDecodeError as e:
                print(f"⚠️ Invalid JSON in {policy_path}: {e}")
                print("Continuing without policy...")
        else:
            print("⚠️ No policy file provided, skipping policy validation")
    
    def validate(self, policy_json: str = None) -> bool:
        """Validate policy JSON structure"""
        try:
            if policy_json:
                policy = json.loads(policy_json)
            elif self.policy:
                policy = self.policy
            else:
                return False
            
            # Check required structure
            if "if" not in policy or "then" not in policy:
                print("❌ Policy missing 'if' or 'then' blocks")
                return False
            
            if "effect" not in policy.get("then", {}):
                print("❌ Policy missing 'effect' in 'then' block")
                return False
            
            print("✅ Policy structure valid")
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
            return False
        except Exception as e:
            print(f"❌ Validation error: {e}")
            return False


if __name__ == "__main__":
    print("Testing PolicyValidator...")
    
    # Test with no policy
    validator = PolicyValidator()
    
    # Test with sample policy
    sample_policy = {
        "if": {
            "allOf": [
                {"not": {"field": "type", "in": ["Microsoft.Web/sites"]}}
            ]
        },
        "then": {"effect": "deny"}
    }
    
    validator.validate(json.dumps(sample_policy))
