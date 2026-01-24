"""
Deployment Manager - Handles Azure deployment using Azure SDK directly
"""

import asyncio
import json
import os
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from azure.identity import ClientSecretCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.web import WebSiteManagementClient
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.eventhub import EventHubManagementClient
from azure.mgmt.keyvault import KeyVaultManagementClient
from azure.mgmt.compute import ComputeManagementClient


class AzureDeploymentManager:
    """Manages Azure deployment using Azure SDK"""
    
    def __init__(self):
        # Load credentials from environment
        self.tenant_id = os.getenv("AZURE_TENANT_ID")
        self.client_id = os.getenv("AZURE_CLIENT_ID")
        self.client_secret = os.getenv("AZURE_CLIENT_SECRET")
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        
        # Validate credentials
        if not all([self.tenant_id, self.client_id, self.client_secret, self.subscription_id]):
            raise ValueError(
                "Missing Azure credentials. Please set the following environment variables:\n"
                "  - AZURE_TENANT_ID\n"
                "  - AZURE_CLIENT_ID\n"
                "  - AZURE_CLIENT_SECRET\n"
                "  - AZURE_SUBSCRIPTION_ID"
            )
        
        # Create credential
        self.credential = ClientSecretCredential(
            tenant_id=self.tenant_id,
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        
        # Create clients
        self.resource_client = ResourceManagementClient(
            self.credential, 
            self.subscription_id
        )
    
    async def deploy_function(self, specs: Dict) -> Dict:
        """Deploy Azure Function"""
        print("🚀 Deploying Azure Function...")
        
        try:
            web_client = WebSiteManagementClient(
                self.credential, 
                self.subscription_id
            )
            
            resource_group = specs.get("resource_group", "automation-rg")
            location = specs.get("location", "eastus")
            function_name = specs["function_name"]
            runtime = specs.get("runtime", "python")
            runtime_version = specs.get("runtime_version", "3.9")
            
            # Create resource group
            print(f"   📦 Creating resource group: {resource_group}")
            self.resource_client.resource_groups.create_or_update(
                resource_group,
                {"location": location}
            )
            
            # Create App Service Plan
            plan_name = f"{function_name}-plan"
            print(f"   📋 Creating App Service Plan: {plan_name}")
            
            plan_poller = web_client.app_service_plans.begin_create_or_update(
                resource_group,
                plan_name,
                {
                    "location": location,
                    "sku": {"name": "Y1", "tier": "Dynamic"},
                    "kind": "functionapp"
                }
            )
            plan_result = plan_poller.result()
            
            # Create Storage Account (required for Functions)
            storage_name = function_name.lower().replace("-", "")[:24] + "stor"
            print(f"   💾 Creating Storage Account: {storage_name}")
            
            storage_client = StorageManagementClient(
                self.credential,
                self.subscription_id
            )
            
            storage_poller = storage_client.storage_accounts.begin_create(
                resource_group,
                storage_name,
                {
                    "location": location,
                    "sku": {"name": "Standard_LRS"},
                    "kind": "StorageV2"
                }
            )
            storage_result = storage_poller.result()
            
            # Get storage connection string
            keys = storage_client.storage_accounts.list_keys(
                resource_group,
                storage_name
            )
            storage_key = keys.keys[0].value
            connection_string = f"DefaultEndpointsProtocol=https;AccountName={storage_name};AccountKey={storage_key};EndpointSuffix=core.windows.net"
            
            # Create Function App
            print(f"   ⚡ Creating Function App: {function_name}")
            
            site_config = {
                "location": location,
                "server_farm_id": plan_result.id,
                "kind": "functionapp",
                "site_config": {
                    "app_settings": [
                        {"name": "AzureWebJobsStorage", "value": connection_string},
                        {"name": "FUNCTIONS_EXTENSION_VERSION", "value": "~4"},
                        {"name": "FUNCTIONS_WORKER_RUNTIME", "value": runtime},
                        {"name": "WEBSITE_CONTENTAZUREFILECONNECTIONSTRING", "value": connection_string},
                        {"name": "WEBSITE_CONTENTSHARE", "value": function_name.lower()}
                    ],
                    "linux_fx_version": f"Python|{runtime_version}" if runtime == "python" else None
                }
            }
            
            function_poller = web_client.web_apps.begin_create_or_update(
                resource_group,
                function_name,
                site_config
            )
            function_result = function_poller.result()
            
            print("   ✅ Azure Function deployed successfully")
            
            return {
                "success": True,
                "resource_group": resource_group,
                "function_name": function_name,
                "function_url": f"https://{function_name}.azurewebsites.net",
                "resources": {
                    "function_app": function_result.id,
                    "app_service_plan": plan_result.id,
                    "storage_account": storage_result.id
                }
            }
            
        except Exception as e:
            print(f"   ❌ Deployment failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def deploy_storage(self, specs: Dict) -> Dict:
        """Deploy Storage Account"""
        print("🚀 Deploying Storage Account...")
        
        try:
            storage_client = StorageManagementClient(
                self.credential,
                self.subscription_id
            )
            
            resource_group = specs.get("resource_group", "automation-rg")
            location = specs.get("location", "eastus")
            storage_name = specs["storage_name"].lower().replace("-", "")[:24]
            tier = specs.get("tier", "Hot")
            replication = specs.get("replication", "LRS")
            
            # Create resource group
            print(f"   📦 Creating resource group: {resource_group}")
            self.resource_client.resource_groups.create_or_update(
                resource_group,
                {"location": location}
            )
            
            # Create storage account
            print(f"   💾 Creating Storage Account: {storage_name}")
            
            storage_poller = storage_client.storage_accounts.begin_create(
                resource_group,
                storage_name,
                {
                    "location": location,
                    "sku": {"name": f"Standard_{replication}"},
                    "kind": "StorageV2",
                    "access_tier": tier,
                    "enable_https_traffic_only": True
                }
            )
            storage_result = storage_poller.result()
            
            print("   ✅ Storage Account deployed successfully")
            
            return {
                "success": True,
                "resource_group": resource_group,
                "storage_name": storage_name,
                "storage_id": storage_result.id,
                "primary_endpoints": storage_result.primary_endpoints.__dict__
            }
            
        except Exception as e:
            print(f"   ❌ Deployment failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def deploy_eventhub(self, specs: Dict) -> Dict:
        """Deploy Event Hub"""
        print("🚀 Deploying Event Hub...")
        
        try:
            eventhub_client = EventHubManagementClient(
                self.credential,
                self.subscription_id
            )
            
            resource_group = specs.get("resource_group", "automation-rg")
            location = specs.get("location", "eastus")
            namespace_name = specs.get("namespace_name", f"{specs['eventhub_name']}-ns")
            eventhub_name = specs["eventhub_name"]
            partition_count = specs.get("partition_count", 2)
            message_retention = specs.get("message_retention", 1)
            
            # Create resource group
            print(f"   📦 Creating resource group: {resource_group}")
            self.resource_client.resource_groups.create_or_update(
                resource_group,
                {"location": location}
            )
            
            # Create Event Hub Namespace
            print(f"   🏢 Creating Event Hub Namespace: {namespace_name}")
            
            namespace_poller = eventhub_client.namespaces.begin_create_or_update(
                resource_group,
                namespace_name,
                {
                    "location": location,
                    "sku": {"name": "Standard", "tier": "Standard"}
                }
            )
            namespace_result = namespace_poller.result()
            
            # Create Event Hub
            print(f"   📨 Creating Event Hub: {eventhub_name}")
            
            eventhub_result = eventhub_client.event_hubs.create_or_update(
                resource_group,
                namespace_name,
                eventhub_name,
                {
                    "partition_count": partition_count,
                    "message_retention_in_days": message_retention
                }
            )
            
            print("   ✅ Event Hub deployed successfully")
            
            return {
                "success": True,
                "resource_group": resource_group,
                "namespace_name": namespace_name,
                "eventhub_name": eventhub_name,
                "namespace_id": namespace_result.id,
                "eventhub_id": eventhub_result.id
            }
            
        except Exception as e:
            print(f"   ❌ Deployment failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def deploy(self, specs: Dict, service_type: str) -> Dict:
        """
        Deploy based on service type
        
        Args:
            specs: Specifications dictionary
            service_type: Type of service to deploy
            
        Returns:
            Deployment results
        """
        
        deployment_map = {
            "function": self.deploy_function,
            "storage": self.deploy_storage,
            "eventhub": self.deploy_eventhub
        }
        
        if service_type not in deployment_map:
            return {
                "success": False,
                "error": f"Unsupported service type: {service_type}"
            }
        
        return await deployment_map[service_type](specs)
    
    async def validate(self, validator_code: str) -> Dict:
        """Execute validation script"""
        
        print("🔍 Running validation script...")
        
        result = {
            "success": False,
            "total_checks": 0,
            "passed_checks": 0,
            "failed_checks": [],
            "output": "",
            "error": ""
        }
        
        try:
            import subprocess
            
            validator_dir = "./validator_workspace"
            os.makedirs(validator_dir, exist_ok=True)
            
            # Write validator file
            validator_file = os.path.join(validator_dir, "validator.js")
            with open(validator_file, 'w') as f:
                f.write(validator_code)
            
            # Create package.json if not exists
            package_json = os.path.join(validator_dir, "package.json")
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
                    cwd=validator_dir,
                    capture_output=True,
                    timeout=180
                )
            
            # Run validator
            print("   🏃 Executing validator...")
            validator_result = subprocess.run(
                ["node", "validator.js"],
                cwd=validator_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if validator_result.returncode == 0:
                try:
                    output_lines = validator_result.stdout.strip().split('\n')
                    json_output = None
                    for line in output_lines:
                        if line.strip().startswith('['):
                            json_output = json.loads(line)
                            break
                    
                    if json_output:
                        result["total_checks"] = len(json_output)
                        result["passed_checks"] = sum(1 for check in json_output if check['status'])
                        result["failed_checks"] = [
                            check for check in json_output if not check['status']
                        ]
                        result["success"] = len(result["failed_checks"]) == 0
                        result["output"] = validator_result.stdout
                        
                        print(f"   ✅ Validation complete: {result['passed_checks']}/{result['total_checks']} passed")
                    else:
                        result["error"] = "Could not parse validator output"
                        result["output"] = validator_result.stdout
                        
                except json.JSONDecodeError:
                    result["error"] = "Invalid JSON output from validator"
                    result["output"] = validator_result.stdout
            else:
                result["error"] = f"Validator execution failed: {validator_result.stderr}"
            
            return result
            
        except Exception as e:
            result["error"] = f"Validation error: {str(e)}"
            return result


async def test():
    """Test deployment manager"""
    
    print("\n" + "="*60)
    print("Testing AzureDeploymentManager")
    print("="*60)
    
    try:
        manager = AzureDeploymentManager()
        print("✅ AzureDeploymentManager initialized successfully")
        print("\nCredentials loaded:")
        print(f"  Tenant ID: {manager.tenant_id[:8]}...")
        print(f"  Client ID: {manager.client_id[:8]}...")
        print(f"  Subscription ID: {manager.subscription_id[:8]}...")
        
    except ValueError as e:
        print(f"\n⚠️  Configuration Error:")
        print(f"  {e}")
        print("\n📝 Please edit your .env file with Azure credentials:")
        print("  nano .env")
        return
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return
    
    print("\n✅ All tests passed!")
    print("\nYou can now run: python main.py")


if __name__ == "__main__":
    asyncio.run(test())
