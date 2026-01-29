"""
AWS Assessment Generator - Core System
Production-ready deployment artifact generator for AWS
"""

import sys
import os
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, List, Optional

backend_path = Path(__file__).parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))


class AWSAutoGenCore:
    """Core system for generating AWS deployment artifacts"""
    
    # AWS Service IAM Policies
    SERVICE_POLICIES = {
        "vpc": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": [
                        "ec2:CreateVpc",
                        "ec2:DeleteVpc",
                        "ec2:DescribeVpcs",
                        "ec2:CreateSubnet",
                        "ec2:DeleteSubnet",
                        "ec2:DescribeSubnets",
                        "ec2:CreateTags",
                        "ec2:DeleteTags",
                        "ec2:ModifyVpcAttribute"
                    ],
                    "Resource": "*"
                }]
            }
        },
        "network_acl": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": [
                        "ec2:CreateNetworkAcl",
                        "ec2:CreateNetworkAclEntry",
                        "ec2:DeleteNetworkAcl",
                        "ec2:DeleteNetworkAclEntry",
                        "ec2:DescribeNetworkAcls",
                        "ec2:ReplaceNetworkAclEntry",
                        "ec2:ReplaceNetworkAclAssociation",
                        "ec2:DescribeVpcs",
                        "ec2:DescribeSubnets",
                        "ec2:CreateTags"
                    ],
                    "Resource": "*"
                }]
            }
        },
        "ec2": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Action": "ec2:*",
                        "Effect": "Allow",
                        "Resource": "*"
                    },
                    {
                        "Effect": "Deny",
                        "Action": "ec2:RunInstances",
                        "Resource": "arn:aws:ec2:*:*:instance/*",
                        "Condition": {
                            "ForAnyValue:StringNotLike": {
                                "ec2:InstanceType": ["t2.nano", "t2.small", "t2.micro", "t2.medium", "t3.micro"]
                            }
                        }
                    }
                ]
            }
        },
        "s3": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": [
                        "s3:CreateBucket",
                        "s3:DeleteBucket",
                        "s3:ListBucket",
                        "s3:PutObject",
                        "s3:GetObject",
                        "s3:DeleteObject",
                        "s3:PutBucketVersioning",
                        "s3:PutBucketEncryption",
                        "s3:PutBucketPublicAccessBlock"
                    ],
                    "Resource": "*"
                }]
            }
        },
        "lambda": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": [
                        "lambda:CreateFunction",
                        "lambda:DeleteFunction",
                        "lambda:GetFunction",
                        "lambda:ListFunctions",
                        "lambda:UpdateFunctionCode",
                        "lambda:UpdateFunctionConfiguration",
                        "lambda:InvokeFunction"
                    ],
                    "Resource": "*"
                }]
            }
        },
        "rds": {
            "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": [
                        "rds:CreateDBInstance",
                        "rds:DeleteDBInstance",
                        "rds:DescribeDBInstances",
                        "rds:ModifyDBInstance",
                        "rds:CreateDBSnapshot",
                        "rds:DeleteDBSnapshot"
                    ],
                    "Resource": "*"
                }]
            }
        }
    }
    
    def __init__(self):
        print("✅ AWS Assessment Generator initialized")
    
    def generate_deployment(self, service_type: str, specifications: dict) -> dict:
        """Generate deployment artifacts for a service"""
        print(f"🔧 Generating {service_type}...")
        
        artifacts = self._generate_complete_artifacts(service_type, specifications)
        
        return {
            "status": "completed",
            "task_description": artifacts["task_description"],
            "policy_json": json.dumps(artifacts["policy"], indent=4),
            "validator_script": artifacts["validator"],
            "test_cases": artifacts["test_cases"],
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "service_type": service_type
            }
        }
    
    def _generate_policy(self, service_type: str) -> dict:
        """Get IAM policy for service type"""
        return self.SERVICE_POLICIES.get(service_type, {
            "ManagedPolicy": "arn:aws:iam::aws:policy/ReadOnlyAccess",
            "InlinePolicy": {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow",
                    "Action": f"{service_type}:*",
                    "Resource": "*"
                }]
            }
        })
    
    def _generate_complete_artifacts(self, service_type: str, specs: dict) -> dict:
        """Route to specific artifact generators"""
        
        generators = {
            "vpc": self._generate_vpc_artifacts,
            "network_acl": self._generate_network_acl_artifacts,
            "ec2": self._generate_ec2_artifacts,
            "s3": self._generate_s3_artifacts,
            "lambda": self._generate_lambda_artifacts,
            "rds": self._generate_rds_artifacts,
            "autoscaling": self._generate_autoscaling_artifacts,
            "load_balancer": self._generate_lb_artifacts,
        }
        
        generator = generators.get(service_type, self._generate_generic_artifacts)
        return generator(specs) if service_type in generators else generator(service_type, specs)
    
    def _generate_vpc_artifacts(self, specs: dict) -> dict:
        """Generate VPC assessment"""
        
        vpc_name = specs.get('vpc_name', 'site1-vpc')
        region = specs.get('region', 'us-east-2')
        vpc_cidr = specs.get('vpc_cidr', '172.168.0.0/16')
        subnet_cidr = specs.get('subnet_cidr', '172.168.1.0/24')
        az = specs.get('availability_zone', 'us-east-2a')
        
        task_description = f'''# AWS VPC Deployment Task

## Scenario
As a cloud architect, you are tasked with creating a Virtual Private Cloud (VPC) named "{vpc_name}" in the {region} region. The VPC should have a specific CIDR range, and you need to create one private subnet in a specific availability zone with a given CIDR block.

## Task Details
* Create a Virtual Private Cloud (VPC) named "{vpc_name}" in the {region} region with the CIDR range set to {vpc_cidr}.
* Additionally, establish a private subnet in availability zone {az} with the CIDR block {subnet_cidr}.

## Specifications
* **VPC Name:** {vpc_name}
* **Region:** {region}
* **VPC CIDR:** {vpc_cidr}
* **Subnet:**
  * Type: Private
  * Availability Zone: {az}
  * CIDR block: {subnet_cidr}

## Validation Criteria
After deployment, verify:
1. VPC exists with correct CIDR range
2. Subnet is created in the correct availability zone
3. Subnet has the correct CIDR block

## Success Criteria
- All validation checks pass
- Resources are properly tagged
- Configuration matches specifications exactly
'''
        
        validator = f'''#!/usr/bin/env python3
"""
VPC Deployment Validator
Validates VPC and subnet configuration
"""
import sys

result = [
    {{"weightage": 0.33, "name": "VPC '{vpc_name}' exists", "status": False}},
    {{"weightage": 0.33, "name": "VPC CIDR is {vpc_cidr}", "status": False}},
    {{"weightage": 0.34, "name": "Subnet exists in {az}", "status": False}}
]

# In production, add AWS SDK validation logic here
# Example:
# import boto3
# ec2 = boto3.client('ec2', region_name='{region}')
# vpcs = ec2.describe_vpcs(Filters=[{{'Name': 'tag:Name', 'Values': ['{vpc_name}']}}])

total = sum([r['weightage'] for r in result if r['status']])
print(f"Score: {{total:.2f}}")
sys.exit(0 if total >= 0.7 else 1)
'''
        
        test_cases = f'''const {{ EC2Client, DescribeVpcsCommand, DescribeSubnetsCommand }} = require('@aws-sdk/client-ec2');

const REGION_NAME = '{region}';
const credentials = {{
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY
}};

const result = [
    {{ weightage: 0.33, name: "VPC '{vpc_name}' exists", status: false, error: '' }},
    {{ weightage: 0.33, name: "VPC CIDR is {vpc_cidr}", status: false, error: '' }},
    {{ weightage: 0.34, name: "Subnet exists in {az}", status: false, error: '' }}
];

async function validateVPC() {{
    try {{
        const ec2 = new EC2Client({{ region: REGION_NAME, credentials }});
        
        // Check VPC
        const vpcData = await ec2.send(new DescribeVpcsCommand({{
            Filters: [{{ Name: "tag:Name", Values: ["{vpc_name}"] }}]
        }}));
        
        if (vpcData.Vpcs && vpcData.Vpcs.length > 0) {{
            result[0].status = true;
            
            if (vpcData.Vpcs[0].CidrBlock === "{vpc_cidr}") {{
                result[1].status = true;
            }} else {{
                result[1].error = `VPC CIDR is ${{vpcData.Vpcs[0].CidrBlock}}, expected {vpc_cidr}`;
            }}
            
            // Check Subnet
            const subnetData = await ec2.send(new DescribeSubnetsCommand({{
                Filters: [
                    {{ Name: "vpc-id", Values: [vpcData.Vpcs[0].VpcId] }},
                    {{ Name: "availability-zone", Values: ["{az}"] }}
                ]
            }}));
            
            if (subnetData.Subnets && subnetData.Subnets.length > 0) {{
                result[2].status = true;
            }} else {{
                result[2].error = "Subnet not found in {az}";
            }}
        }} else {{
            result[0].error = "VPC '{vpc_name}' not found";
            result[1].error = "VPC not found to validate CIDR";
            result[2].error = "VPC not found to validate subnet";
        }}
    }} catch (error) {{
        const errorMessage = `VPC validation error: ${{error.message}}`;
        result.forEach(r => {{ r.error = r.error || errorMessage; }});
    }}
    
    return result;
}}

async function main() {{
    const testResult = await validateVPC();
    console.log("Validation Result:", JSON.stringify(testResult, null, 2));
    const totalScore = testResult.reduce((sum, r) => sum + (r.status ? r.weightage : 0), 0);
    console.log(`Total Score: ${{totalScore.toFixed(2)}}`);
    process.exit(totalScore >= 0.7 ? 0 : 1);
}}

main();
'''
        
        return {
            "task_description": task_description,
            "policy": self._generate_policy("vpc"),
            "validator": validator,
            "test_cases": test_cases
        }
    
    def _generate_network_acl_artifacts(self, specs: dict) -> dict:
        """Generate Network ACL assessment"""
        
        acl_name = specs.get('acl_name', 'Usernetwork')
        region = specs.get('region', 'us-east-2')
        
        task_description = f'''# AWS Network ACL Configuration Task

## Scenario
Configure an AWS Network ACL named "{acl_name}" with specific inbound and outbound rules to control traffic flow.

## Task Details
* Create Network ACL named "{acl_name}"
* Configure Inbound Rules:
  * Allow MySQL/Aurora (port 3306)
  * Deny RDP (port 3389)
* Configure Outbound Rules:
  * Allow Oracle (port 1521)
  * Deny WinRM-HTTP (port 5985)

## Specifications
* **Network ACL Name:** {acl_name}
* **Region:** {region}
* **Inbound Rules:**
  * Rule 100: Allow TCP port 3306 (MySQL/Aurora)
  * Rule 110: Deny TCP port 3389 (RDP)
* **Outbound Rules:**
  * Rule 100: Allow TCP port 1521 (Oracle)
  * Rule 110: Deny TCP port 5985 (WinRM-HTTP)

## Validation Criteria
Verify all rules are configured correctly with proper rule numbers and actions.
'''
        
        validator = '''#!/usr/bin/env python3
"""
Network ACL Validator
Validates Network ACL rules configuration
"""
import sys

result = [
    {"weightage": 0.20, "name": "Network ACL exists", "status": False},
    {"weightage": 0.20, "name": "Allow MySQL inbound", "status": False},
    {"weightage": 0.20, "name": "Deny RDP inbound", "status": False},
    {"weightage": 0.20, "name": "Allow Oracle outbound", "status": False},
    {"weightage": 0.20, "name": "Deny WinRM outbound", "status": False}
]

# Add boto3 validation logic here

total = sum([r['weightage'] for r in result if r['status']])
print(f"Score: {total:.2f}")
sys.exit(0 if total >= 0.7 else 1)
'''
        
        test_cases = f'''const {{ EC2Client, DescribeNetworkAclsCommand }} = require('@aws-sdk/client-ec2');

const REGION_NAME = '{region}';
const credentials = {{
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY
}};

const result = [
    {{ weightage: 0.2, name: "'{acl_name}' Network ACL is available", status: false, error: '' }},
    {{ weightage: 0.2, name: "Allow 'MySQL/Aurora' in Inbound Rules", status: false, error: '' }},
    {{ weightage: 0.2, name: "Deny 'RDP' in Inbound Rules", status: false, error: '' }},
    {{ weightage: 0.2, name: "Allow 'Oracle' in Outbound Rules", status: false, error: '' }},
    {{ weightage: 0.2, name: "Deny 'WinRM-HTTP' in Outbound Rules", status: false, error: '' }}
];

async function checkNetworkACL() {{
    try {{
        const ec2 = new EC2Client({{ region: REGION_NAME, credentials }});
        
        const data = await ec2.send(new DescribeNetworkAclsCommand({{
            Filters: [{{ Name: "tag:Name", Values: ["{acl_name}"] }}]
        }}));
        
        if (data.NetworkAcls && data.NetworkAcls.length > 0) {{
            result[0].status = true;
            
            const entries = data.NetworkAcls[0].Entries;
            
            // Check Inbound MySQL (port 3306)
            const inboundMySQL = entries.find(r => 
                r.PortRange && r.PortRange.From === 3306 && r.RuleAction === 'allow' && !r.Egress
            );
            result[1].status = !!inboundMySQL;
            if (!inboundMySQL) result[1].error = "MySQL/Aurora allow rule not found";
            
            // Check Inbound RDP deny (port 3389)
            const inboundRDP = entries.find(r => 
                r.PortRange && r.PortRange.From === 3389 && r.RuleAction === 'deny' && !r.Egress
            );
            result[2].status = !!inboundRDP;
            if (!inboundRDP) result[2].error = "RDP deny rule not found";
            
            // Check Outbound Oracle (port 1521)
            const outboundOracle = entries.find(r => 
                r.PortRange && r.PortRange.From === 1521 && r.RuleAction === 'allow' && r.Egress
            );
            result[3].status = !!outboundOracle;
            if (!outboundOracle) result[3].error = "Oracle allow rule not found";
            
            // Check Outbound WinRM deny (port 5985)
            const outboundWinRM = entries.find(r => 
                r.PortRange && r.PortRange.From === 5985 && r.RuleAction === 'deny' && r.Egress
            );
            result[4].status = !!outboundWinRM;
            if (!outboundWinRM) result[4].error = "WinRM-HTTP deny rule not found";
        }} else {{
            result[0].error = `Network ACL '{acl_name}' not found`;
            result.slice(1).forEach(r => r.error = "ACL not found");
        }}
    }} catch (error) {{
        result.forEach(r => {{ r.error = `Error: ${{error.message}}`; }});
    }}
    
    return result;
}}

async function main() {{
    const testResult = await checkNetworkACL();
    console.log("Validation Result:", JSON.stringify(testResult, null, 2));
    const totalScore = testResult.reduce((sum, r) => sum + (r.status ? r.weightage : 0), 0);
    console.log(`Total Score: ${{totalScore.toFixed(2)}}`);
    process.exit(totalScore >= 0.7 ? 0 : 1);
}}

main();
'''
        
        return {
            "task_description": task_description,
            "policy": self._generate_policy("network_acl"),
            "validator": validator,
            "test_cases": test_cases
        }
    
    def _generate_ec2_artifacts(self, specs: dict) -> dict:
        """Generate EC2 instance assessment"""
        return self._generate_generic_artifacts("ec2", specs)
    
    def _generate_s3_artifacts(self, specs: dict) -> dict:
        """Generate S3 bucket assessment"""
        return self._generate_generic_artifacts("s3", specs)
    
    def _generate_lambda_artifacts(self, specs: dict) -> dict:
        """Generate Lambda function assessment"""
        return self._generate_generic_artifacts("lambda", specs)
    
    def _generate_rds_artifacts(self, specs: dict) -> dict:
        """Generate RDS database assessment"""
        return self._generate_generic_artifacts("rds", specs)
    
    def _generate_autoscaling_artifacts(self, specs: dict) -> dict:
        """Generate Auto Scaling assessment"""
        return self._generate_generic_artifacts("autoscaling", specs)
    
    def _generate_lb_artifacts(self, specs: dict) -> dict:
        """Generate Load Balancer assessment"""
        return self._generate_generic_artifacts("load_balancer", specs)
    
    def _generate_generic_artifacts(self, service_type: str, specs: dict) -> dict:
        """Generic fallback for undefined services"""
        name = specs.get('resource_name', f'{service_type}-resource')
        region = specs.get('region', 'us-east-2')
        
        task_description = f"""# AWS {service_type.upper()} Deployment Task

## Scenario
Deploy and configure {service_type} resource in AWS.

## Task Details
* **Resource Name:** {name}
* **Region:** {region}
* **Service:** {service_type}

## Specifications
Configure the {service_type} according to best practices and requirements.

## Validation
Run the provided validator script after deployment to verify configuration.
"""
        
        validator = f'''#!/usr/bin/env python3
"""
{service_type.upper()} Validator
"""
import sys

result = [
    {{"weightage": 0.50, "name": "{service_type} exists", "status": False}},
    {{"weightage": 0.50, "name": "Configuration correct", "status": False}}
]

# Add AWS SDK validation logic here

total = sum([r['weightage'] for r in result if r['status']])
print(f"Score: {{total:.2f}}")
sys.exit(0 if total >= 0.7 else 1)
'''
        
        test_cases = f'''const credentials = {{
    accessKeyId: process.env.AWS_ACCESS_KEY_ID,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY
}};

const result = [
    {{ weightage: 0.50, name: "{service_type} exists", status: false, error: '' }},
    {{ weightage: 0.50, name: "Configuration correct", status: false, error: '' }}
];

async function validate() {{
    console.log("Validating {service_type}...");
    // Add AWS SDK validation logic here
    return result;
}}

async function main() {{
    const testResult = await validate();
    console.log("Validation Result:", JSON.stringify(testResult, null, 2));
    const totalScore = testResult.reduce((sum, r) => sum + (r.status ? r.weightage : 0), 0);
    console.log(`Total Score: ${{totalScore.toFixed(2)}}`);
    process.exit(totalScore >= 0.7 ? 0 : 1);
}}

main();
'''
        
        return {
            "task_description": task_description,
            "policy": self._generate_policy(service_type),
            "validator": validator,
            "test_cases": test_cases
        }
    
    def generate_complex_infrastructure(self, description: str, requirements: dict) -> dict:
        """Generate multi-service infrastructure"""
        services = requirements.get('services', ['vpc'])
        infrastructure = {}
        
        for service in services:
            service_specs = requirements.get(f'{service}_specs', {})
            result = self.generate_deployment(service, service_specs)
            infrastructure[service] = result
        
        return {
            "status": "completed",
            "services": infrastructure,
            "description": description,
            "metadata": {"generated_at": datetime.now().isoformat()}
        }


if __name__ == "__main__":
    # Test the core system
    core = AWSAutoGenCore()
    
    # Test VPC generation
    vpc_specs = {
        'vpc_name': 'test-vpc',
        'region': 'us-east-2',
        'vpc_cidr': '10.0.0.0/16',
        'subnet_cidr': '10.0.1.0/24',
        'availability_zone': 'us-east-2a'
    }
    
    result = core.generate_deployment('vpc', vpc_specs)
    print("\n✅ VPC Deployment Generated")
    print(f"Status: {result['status']}")