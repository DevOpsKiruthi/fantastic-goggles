"""
AWS AutoGen Agents
Specialized agents for different AWS deployment tasks
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional
import json

backend_path = Path(__file__).parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from aws_autogen_core import AWSAutoGenCore


class AWSDeploymentAgent:
    """Base agent for AWS deployments"""
    
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.core = AWSAutoGenCore()
        
    def process_request(self, request: dict) -> dict:
        """Process deployment request"""
        raise NotImplementedError("Subclasses must implement process_request")


class AWSNetworkingAgent(AWSDeploymentAgent):
    """Agent specialized in AWS networking services"""
    
    def __init__(self):
        super().__init__(
            name="NetworkingAgent",
            role="AWS Networking Specialist"
        )
        self.supported_services = [
            "vpc", "subnet", "route_table", "internet_gateway",
            "nat_gateway", "network_acl", "security_group",
            "vpc_peering", "transit_gateway"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process networking deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by NetworkingAgent",
                "supported_services": self.supported_services
            }
        
        print(f"🌐 {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)
    
    def design_network_architecture(self, requirements: dict) -> dict:
        """Design complete network architecture"""
        architecture = {
            "vpc": requirements.get('vpc_specs', {}),
            "subnets": requirements.get('subnet_specs', []),
            "routing": requirements.get('routing_specs', {}),
            "security": requirements.get('security_specs', {})
        }
        
        deployments = {}
        
        # Generate VPC
        if architecture['vpc']:
            vpc_result = self.core.generate_deployment('vpc', architecture['vpc'])
            deployments['vpc'] = vpc_result
        
        # Generate Network ACLs
        if 'network_acls' in architecture['security']:
            nacl_result = self.core.generate_deployment(
                'network_acl',
                architecture['security']['network_acls']
            )
            deployments['network_acl'] = nacl_result
        
        return {
            "status": "completed",
            "agent": self.name,
            "architecture": architecture,
            "deployments": deployments
        }


class AWSComputeAgent(AWSDeploymentAgent):
    """Agent specialized in AWS compute services"""
    
    def __init__(self):
        super().__init__(
            name="ComputeAgent",
            role="AWS Compute Specialist"
        )
        self.supported_services = [
            "ec2", "autoscaling", "lambda", "ecs", "eks",
            "elastic_beanstalk", "batch"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process compute deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by ComputeAgent",
                "supported_services": self.supported_services
            }
        
        print(f"💻 {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)


class AWSDatabaseAgent(AWSDeploymentAgent):
    """Agent specialized in AWS database services"""
    
    def __init__(self):
        super().__init__(
            name="DatabaseAgent",
            role="AWS Database Specialist"
        )
        self.supported_services = [
            "rds", "dynamodb", "redshift", "elasticache",
            "neptune", "documentdb", "keyspaces"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process database deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by DatabaseAgent",
                "supported_services": self.supported_services
            }
        
        print(f"🗄️ {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)


class AWSStorageAgent(AWSDeploymentAgent):
    """Agent specialized in AWS storage services"""
    
    def __init__(self):
        super().__init__(
            name="StorageAgent",
            role="AWS Storage Specialist"
        )
        self.supported_services = [
            "s3", "ebs", "efs", "fsx", "glacier",
            "storage_gateway", "backup"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process storage deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by StorageAgent",
                "supported_services": self.supported_services
            }
        
        print(f"💾 {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)


class AWSIntegrationAgent(AWSDeploymentAgent):
    """Agent specialized in AWS integration services"""
    
    def __init__(self):
        super().__init__(
            name="IntegrationAgent",
            role="AWS Integration Specialist"
        )
        self.supported_services = [
            "api_gateway", "sqs", "sns", "eventbridge",
            "step_functions", "mq", "kinesis"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process integration service deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by IntegrationAgent",
                "supported_services": self.supported_services
            }
        
        print(f"🔗 {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)


class AWSLoadBalancingAgent(AWSDeploymentAgent):
    """Agent specialized in AWS load balancing"""
    
    def __init__(self):
        super().__init__(
            name="LoadBalancingAgent",
            role="AWS Load Balancing Specialist"
        )
        self.supported_services = [
            "load_balancer", "target_group", "alb", "nlb", "clb"
        ]
    
    def process_request(self, request: dict) -> dict:
        """Process load balancing deployment request"""
        service_type = request.get('service_type')
        specifications = request.get('specifications', {})
        
        if service_type not in self.supported_services:
            return {
                "status": "error",
                "message": f"Service '{service_type}' not supported by LoadBalancingAgent",
                "supported_services": self.supported_services
            }
        
        print(f"⚖️ {self.name} processing {service_type}...")
        return self.core.generate_deployment(service_type, specifications)


class AWSAgentOrchestrator:
    """Orchestrates multiple AWS agents for complex deployments"""
    
    def __init__(self):
        self.agents = {
            "networking": AWSNetworkingAgent(),
            "compute": AWSComputeAgent(),
            "database": AWSDatabaseAgent(),
            "storage": AWSStorageAgent(),
            "integration": AWSIntegrationAgent(),
            "load_balancing": AWSLoadBalancingAgent()
        }
        
        # Service to agent mapping
        self.service_mapping = {}
        for agent_type, agent in self.agents.items():
            for service in agent.supported_services:
                self.service_mapping[service] = agent_type
        
        print("✅ AWS Agent Orchestrator initialized with agents:")
        for name, agent in self.agents.items():
            print(f"   • {agent.name} ({len(agent.supported_services)} services)")
    
    def route_request(self, service_type: str, specifications: dict) -> dict:
        """Route request to appropriate agent"""
        agent_type = self.service_mapping.get(service_type)
        
        if not agent_type:
            return {
                "status": "error",
                "message": f"No agent found for service '{service_type}'",
                "available_services": list(self.service_mapping.keys())
            }
        
        agent = self.agents[agent_type]
        request = {
            "service_type": service_type,
            "specifications": specifications
        }
        
        return agent.process_request(request)
    
    def execute_multi_service_deployment(self, services: List[dict]) -> dict:
        """Execute deployment across multiple services"""
        results = {}
        
        for service_config in services:
            service_type = service_config.get('type')
            specs = service_config.get('specifications', {})
            
            print(f"\n📦 Deploying {service_type}...")
            result = self.route_request(service_type, specs)
            results[service_type] = result
        
        # Calculate overall status
        all_completed = all(
            r.get('status') == 'completed' 
            for r in results.values() 
            if 'status' in r
        )
        
        return {
            "status": "completed" if all_completed else "partial",
            "total_services": len(services),
            "completed_services": sum(
                1 for r in results.values() 
                if r.get('status') == 'completed'
            ),
            "results": results
        }
    
    def get_agent_capabilities(self) -> dict:
        """Get capabilities of all agents"""
        capabilities = {}
        
        for agent_type, agent in self.agents.items():
            capabilities[agent_type] = {
                "name": agent.name,
                "role": agent.role,
                "services": agent.supported_services,
                "service_count": len(agent.supported_services)
            }
        
        return capabilities


if __name__ == "__main__":
    # Test the agent system
    orchestrator = AWSAgentOrchestrator()
    
    # Test routing
    print("\n🧪 Testing agent routing...")
    
    vpc_request = orchestrator.route_request('vpc', {
        'vpc_name': 'test-vpc',
        'region': 'us-east-2'
    })
    
    print(f"\nVPC Deployment Status: {vpc_request.get('status')}")
    
    # Test multi-service deployment
    print("\n🧪 Testing multi-service deployment...")
    
    services = [
        {
            "type": "vpc",
            "specifications": {"vpc_name": "app-vpc", "region": "us-west-2"}
        },
        {
            "type": "s3",
            "specifications": {"resource_name": "app-bucket", "region": "us-west-2"}
        }
    ]
    
    multi_result = orchestrator.execute_multi_service_deployment(services)
    print(f"\nMulti-service deployment: {multi_result['completed_services']}/{multi_result['total_services']} completed")