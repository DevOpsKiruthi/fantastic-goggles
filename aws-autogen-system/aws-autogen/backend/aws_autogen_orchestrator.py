"""
AWS AutoGen Orchestrator
Main entry point for AWS assessment generation with agent coordination
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import json

backend_path = Path(__file__).parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from aws_autogen_core import AWSAutoGenCore
from aws_autogen_agents import AWSAgentOrchestrator


class AWSAutoGenOrchestrator:
    """Main orchestrator for AWS AutoGen system"""
    
    def __init__(self):
        self.core = AWSAutoGenCore()
        self.agent_orchestrator = AWSAgentOrchestrator()
        
        self.service_categories = {
            "networking": [
                "vpc", "subnet", "route_table", "internet_gateway",
                "nat_gateway", "network_acl", "security_group",
                "vpc_peering", "transit_gateway"
            ],
            "compute": [
                "ec2", "autoscaling", "lambda", "ecs", "eks",
                "elastic_beanstalk", "batch"
            ],
            "database": [
                "rds", "dynamodb", "redshift", "elasticache",
                "neptune", "documentdb", "keyspaces"
            ],
            "storage": [
                "s3", "ebs", "efs", "fsx", "glacier",
                "storage_gateway", "backup"
            ],
            "integration": [
                "api_gateway", "sqs", "sns", "eventbridge",
                "step_functions", "mq", "kinesis"
            ],
            "load_balancing": [
                "load_balancer", "target_group", "alb", "nlb", "clb"
            ],
            "security": [
                "iam", "kms", "secrets_manager", "certificate_manager",
                "waf", "shield", "guardduty"
            ],
            "monitoring": [
                "cloudwatch", "cloudtrail", "config", "systems_manager"
            ]
        }
        
        print("✅ AWS AutoGen Orchestrator initialized")
        print(f"   📊 {len(self.service_categories)} service categories")
        print(f"   🔧 {sum(len(svcs) for svcs in self.service_categories.values())} services available")
    
    def generate_single_service(self, service_type: str, specifications: dict) -> dict:
        """
        Generate deployment for a single AWS service
        
        Args:
            service_type: Type of AWS service (e.g., 'vpc', 'ec2', 's3')
            specifications: Service-specific configuration parameters
            
        Returns:
            Deployment package with task description, policy, validator, and test cases
        """
        print(f"\n🎯 Generating single service: {service_type}")
        print(f"   Specifications: {json.dumps(specifications, indent=2)}")
        
        # Route through agent orchestrator
        result = self.agent_orchestrator.route_request(service_type, specifications)
        
        if result.get('status') == 'error':
            print(f"   ❌ Error: {result.get('message')}")
        else:
            print(f"   ✅ Generated successfully")
        
        return result
    
    def generate_scenario(self, scenario_name: str, description: str, requirements: dict) -> dict:
        """
        Generate complete scenario with multiple services
        
        Args:
            scenario_name: Name of the deployment scenario
            description: Detailed description of what to deploy
            requirements: Dictionary containing service specifications
            
        Returns:
            Complete scenario package with all service deployments
        """
        print(f"\n🗂️ Generating scenario: {scenario_name}")
        print(f"   Description: {description}")
        
        # Extract services from requirements
        services = requirements.get('services', [])
        
        if isinstance(services, list):
            # New format: list of service configurations
            service_configs = []
            for service in services:
                if isinstance(service, dict):
                    service_configs.append(service)
                else:
                    # Simple service name
                    service_configs.append({
                        'type': service,
                        'specifications': requirements.get(f'{service}_specs', {})
                    })
            
            result = self.agent_orchestrator.execute_multi_service_deployment(service_configs)
            result["scenario_name"] = scenario_name
            result["scenario_description"] = description
            
        else:
            # Legacy format: use core directly
            result = self.core.generate_complex_infrastructure(description, requirements)
            result["scenario_name"] = scenario_name
        
        print(f"   ✅ Scenario generated with {result.get('completed_services', 0)} services")
        
        return result
    
    def list_available_services(self) -> dict:
        """
        Get all available services organized by category
        
        Returns:
            Dictionary of service categories and their services
        """
        return self.service_categories
    
    def get_service_category(self, service_type: str) -> Optional[str]:
        """
        Get the category for a specific service
        
        Args:
            service_type: Type of AWS service
            
        Returns:
            Category name or None if not found
        """
        for category, services in self.service_categories.items():
            if service_type in services:
                return category
        return None
    
    def export_deployment(self, deployment_package: dict, output_dir: str) -> dict:
        """
        Export deployment package to files
        
        Args:
            deployment_package: Generated deployment package
            output_dir: Directory to export files to
            
        Returns:
            Export status and file locations
        """
        from pathlib import Path
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        exported_files = {}
        
        # Export task description
        if "task_description" in deployment_package:
            task_file = output_path / "task_description.md"
            task_file.write_text(deployment_package["task_description"])
            exported_files["task_description"] = str(task_file)
            print(f"   📄 Exported: {task_file.name}")
        
        # Export IAM policy
        if "policy_json" in deployment_package:
            policy_file = output_path / "iam-policy.json"
            policy_file.write_text(deployment_package["policy_json"])
            exported_files["policy"] = str(policy_file)
            print(f"   🔐 Exported: {policy_file.name}")
        
        # Export validator script
        if "validator_script" in deployment_package:
            validator_file = output_path / "validator.py"
            validator_file.write_text(deployment_package["validator_script"])
            validator_file.chmod(0o755)  # Make executable
            exported_files["validator"] = str(validator_file)
            print(f"   ✅ Exported: {validator_file.name}")
        
        # Export test cases
        if "test_cases" in deployment_package:
            test_file = output_path / "test-cases.js"
            test_file.write_text(deployment_package["test_cases"])
            exported_files["test_cases"] = str(test_file)
            print(f"   🧪 Exported: {test_file.name}")
        
        # Export metadata
        metadata = deployment_package.get('metadata', {})
        metadata['export_timestamp'] = datetime.now().isoformat()
        metadata_file = output_path / "metadata.json"
        metadata_file.write_text(json.dumps(metadata, indent=2))
        exported_files["metadata"] = str(metadata_file)
        print(f"   📋 Exported: {metadata_file.name}")
        
        return {
            "status": "exported",
            "output_dir": str(output_path),
            "files": exported_files,
            "count": len(exported_files)
        }
    
    def export_scenario(self, scenario_package: dict, output_dir: str) -> dict:
        """
        Export multi-service scenario to organized directory structure
        
        Args:
            scenario_package: Generated scenario package
            output_dir: Base directory for export
            
        Returns:
            Export status with file locations
        """
        from pathlib import Path
        
        base_path = Path(output_dir)
        base_path.mkdir(parents=True, exist_ok=True)
        
        scenario_name = scenario_package.get('scenario_name', 'scenario')
        
        # Create scenario README
        readme_content = f"""# {scenario_name}

{scenario_package.get('scenario_description', '')}

## Generated Services

"""
        
        results = scenario_package.get('results', scenario_package.get('services', {}))
        exported_services = {}
        
        for service_type, service_result in results.items():
            if service_result.get('status') == 'completed':
                # Create service directory
                service_dir = base_path / service_type
                export_result = self.export_deployment(service_result, str(service_dir))
                exported_services[service_type] = export_result
                
                readme_content += f"- **{service_type}**: `{service_type}/`\n"
        
        # Write README
        readme_file = base_path / "README.md"
        readme_file.write_text(readme_content)
        
        print(f"\n✅ Scenario exported to: {base_path}")
        print(f"   📦 Services: {len(exported_services)}")
        
        return {
            "status": "exported",
            "scenario_name": scenario_name,
            "output_dir": str(base_path),
            "services": exported_services,
            "readme": str(readme_file)
        }
    
    def validate_specifications(self, service_type: str, specifications: dict) -> dict:
        """
        Validate service specifications before generation
        
        Args:
            service_type: Type of AWS service
            specifications: Service specifications to validate
            
        Returns:
            Validation result with errors if any
        """
        errors = []
        warnings = []
        
        # Basic validation
        if not service_type:
            errors.append("Service type is required")
        
        category = self.get_service_category(service_type)
        if not category:
            errors.append(f"Unknown service type: {service_type}")
        
        # Service-specific validation
        if service_type == 'vpc':
            if not specifications.get('vpc_cidr'):
                warnings.append("VPC CIDR not specified, will use default")
            if not specifications.get('region'):
                warnings.append("Region not specified, will use default (us-east-2)")
        
        elif service_type == 'ec2':
            if not specifications.get('instance_type'):
                warnings.append("Instance type not specified")
            if not specifications.get('ami_id'):
                warnings.append("AMI ID not specified")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "service_type": service_type,
            "category": category
        }
    
    def get_agent_info(self) -> dict:
        """Get information about available agents"""
        return self.agent_orchestrator.get_agent_capabilities()
    
    def generate_documentation(self, service_type: str) -> str:
        """
        Generate documentation for a service type
        
        Args:
            service_type: AWS service type
            
        Returns:
            Markdown documentation
        """
        category = self.get_service_category(service_type)
        
        doc = f"""# AWS {service_type.upper()} Deployment Guide

## Service Information
- **Service:** {service_type}
- **Category:** {category or 'Unknown'}

## Common Specifications

"""
        
        if service_type == 'vpc':
            doc += """- `vpc_name`: Name of the VPC
- `region`: AWS region (default: us-east-2)
- `vpc_cidr`: CIDR block for VPC
- `subnet_cidr`: CIDR block for subnet
- `availability_zone`: Availability zone for subnet

## Example

```python
specifications = {
    'vpc_name': 'my-vpc',
    'region': 'us-east-2',
    'vpc_cidr': '10.0.0.0/16',
    'subnet_cidr': '10.0.1.0/24',
    'availability_zone': 'us-east-2a'
}
```
"""
        elif service_type == 'network_acl':
            doc += """- `acl_name`: Name of the Network ACL
- `region`: AWS region
- `inbound_rules`: List of inbound rules
- `outbound_rules`: List of outbound rules

## Example

```python
specifications = {
    'acl_name': 'my-acl',
    'region': 'us-east-2'
}
```
"""
        else:
            doc += f"""- `resource_name`: Name of the {service_type} resource
- `region`: AWS region (default: us-east-2)

## Example

```python
specifications = {{
    'resource_name': 'my-{service_type}',
    'region': 'us-east-2'
}}
```
"""
        
        return doc


if __name__ == "__main__":
    # Test the orchestrator
    orchestrator = AWSAutoGenOrchestrator()
    
    print("\n" + "="*60)
    print("AWS AutoGen Orchestrator - Test Suite")
    print("="*60)
    
    # Test 1: List services
    print("\n📋 Available Services:")
    for category, services in orchestrator.list_available_services().items():
        print(f"\n{category.upper()}:")
        for service in services[:3]:  # Show first 3
            print(f"  • {service}")
    
    # Test 2: Generate single service
    print("\n🧪 Test: Single VPC Deployment")
    vpc_result = orchestrator.generate_single_service('vpc', {
        'vpc_name': 'test-vpc',
        'region': 'us-east-2',
        'vpc_cidr': '10.0.0.0/16'
    })
    
    # Test 3: Export
    if vpc_result.get('status') == 'completed':
        print("\n📦 Exporting deployment...")
        export_result = orchestrator.export_deployment(vpc_result, './output/vpc-test')
        print(f"   Exported {export_result['count']} files")
    
    print("\n✅ Orchestrator tests completed")