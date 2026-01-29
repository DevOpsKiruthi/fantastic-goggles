# AWS Assessment Generator - AutoGen System

A comprehensive system for automatically generating AWS deployment assessments, IAM policies, validators, and test cases using a multi-agent architecture.

## 🏗️ Project Structure

```
aws-assessment/
├── backend/
│   ├── __init__.py
│   ├── aws_autogen_core.py          ⭐ Core generation engine
│   ├── aws_autogen_agents.py        ⭐ Specialized agents
│   ├── aws_autogen_orchestrator.py  ⭐ Main orchestrator
│   └── aws_database_manager.py      📊 Database operations
│
├── frontend/
│   ├── aws_app.py                   ✅ Main Streamlit UI
│   └── aws_autogen_app.py           ⭐ Advanced AutoGen UI
│
├── .env                             🔐 Configuration
├── requirements.txt                 📦 Dependencies
└── README.md                        📖 This file
```

## ✨ Features

### Core Capabilities
- **Multi-Agent Architecture**: Specialized agents for different AWS service categories
- **Automated Artifact Generation**: Task descriptions, IAM policies, validators, test cases
- **Template Library**: Save and reuse assessment templates
- **Batch Generation**: Generate multiple assessments at once
- **Database Persistence**: SQLite database for templates and deployments
- **Export Options**: ZIP packages with all deployment artifacts

### Supported AWS Services

#### Networking (6 services)
- VPC, Subnet, Network ACL, Security Group
- Route Table, Internet Gateway, NAT Gateway

#### Compute (7 services)
- EC2, Auto Scaling, Lambda
- ECS, EKS, Elastic Beanstalk, Batch

#### Database (7 services)
- RDS, DynamoDB, Redshift
- ElastiCache, Neptune, DocumentDB, Keyspaces

#### Storage (7 services)
- S3, EBS, EFS, FSx
- Glacier, Storage Gateway, Backup

#### Integration (7 services)
- API Gateway, SQS, SNS
- EventBridge, Step Functions, MQ, Kinesis

#### Load Balancing (5 services)
- Application Load Balancer (ALB)
- Network Load Balancer (NLB)
- Classic Load Balancer (CLB)
- Target Groups

## 🚀 Quick Start

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd aws-assessment
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Initialize database**
```bash
python backend/aws_database_manager.py
```

### Running the Application

#### Basic Interface
```bash
streamlit run frontend/aws_app.py
```

#### Advanced AutoGen Interface
```bash
streamlit run frontend/aws_autogen_app.py
```

## 📖 Usage Guide

### 1. Single Service Deployment

```python
from backend.aws_autogen_orchestrator import AWSAutoGenOrchestrator

orchestrator = AWSAutoGenOrchestrator()

# Generate VPC deployment
result = orchestrator.generate_single_service('vpc', {
    'vpc_name': 'production-vpc',
    'region': 'us-east-2',
    'vpc_cidr': '10.0.0.0/16',
    'subnet_cidr': '10.0.1.0/24',
    'availability_zone': 'us-east-2a'
})

# Export to files
export_result = orchestrator.export_deployment(result, './output/vpc')
```

### 2. Multi-Service Scenario

```python
# Define scenario
services = [
    {
        'type': 'vpc',
        'specifications': {
            'vpc_name': 'app-vpc',
            'region': 'us-west-2',
            'vpc_cidr': '172.16.0.0/16'
        }
    },
    {
        'type': 's3',
        'specifications': {
            'resource_name': 'app-storage',
            'region': 'us-west-2'
        }
    },
    {
        'type': 'rds',
        'specifications': {
            'resource_name': 'app-database',
            'region': 'us-west-2'
        }
    }
]

requirements = {'services': services}

result = orchestrator.generate_scenario(
    scenario_name="Multi-Tier Application",
    description="Complete infrastructure for 3-tier app",
    requirements=requirements
)

# Export scenario
orchestrator.export_scenario(result, './output/scenarios/multi-tier')
```

### 3. Using Templates

```python
from backend.aws_database_manager import AWSAssessmentDatabase

db = AWSAssessmentDatabase()

# Save template
template_id = db.save_template(
    service_type="vpc",
    category="networking",
    name="Standard Production VPC",
    description="Standard VPC for production workloads",
    specifications={
        'vpc_cidr': '10.0.0.0/16',
        'region': 'us-east-2',
        'availability_zone': 'us-east-2a'
    }
)

# Retrieve and use template
template = db.get_template(template_id)
result = orchestrator.generate_single_service(
    template['service_type'],
    template['specifications']
)
```

### 4. Batch Generation

```python
import pandas as pd

# Create batch specifications
batch_data = pd.DataFrame([
    {'service_type': 'vpc', 'vpc_name': 'vpc-1', 'region': 'us-east-1'},
    {'service_type': 'vpc', 'vpc_name': 'vpc-2', 'region': 'us-west-2'},
    {'service_type': 's3', 'resource_name': 'bucket-1', 'region': 'us-east-1'}
])

# Generate all
results = []
for _, row in batch_data.iterrows():
    service_type = row['service_type']
    specs = {k: v for k, v in row.items() if k != 'service_type'}
    
    result = orchestrator.generate_single_service(service_type, specs)
    results.append(result)
```

## 🤖 Agent Architecture

### Available Agents

1. **NetworkingAgent**
   - VPC, Subnets, Network ACLs
   - Security Groups, Route Tables
   - Internet Gateways, NAT Gateways

2. **ComputeAgent**
   - EC2 Instances
   - Auto Scaling Groups
   - Lambda Functions
   - ECS/EKS Clusters

3. **DatabaseAgent**
   - RDS Instances
   - DynamoDB Tables
   - Redshift Clusters
   - ElastiCache

4. **StorageAgent**
   - S3 Buckets
   - EBS Volumes
   - EFS File Systems

5. **IntegrationAgent**
   - API Gateway
   - SQS Queues
   - SNS Topics
   - EventBridge Rules

6. **LoadBalancingAgent**
   - Application Load Balancers
   - Network Load Balancers
   - Target Groups

### Agent Orchestration

The orchestrator automatically routes requests to the appropriate agent:

```python
# Request is automatically routed to NetworkingAgent
vpc_result = orchestrator.generate_single_service('vpc', specs)

# Request is automatically routed to StorageAgent
s3_result = orchestrator.generate_single_service('s3', specs)
```

## 📦 Generated Artifacts

Each deployment generates 4 key artifacts:

### 1. Task Description (Markdown)
```markdown
# AWS VPC Deployment Task

## Scenario
As a cloud architect, you are tasked with...

## Specifications
* VPC Name: production-vpc
* Region: us-east-2
* VPC CIDR: 10.0.0.0/16
...
```

### 2. IAM Policy (JSON)
```json
{
  "ManagedPolicy": "arn:aws:iam::aws:policy/IAMReadOnlyAccess",
  "InlinePolicy": {
    "Version": "2012-10-17",
    "Statement": [
      {
        "Effect": "Allow",
        "Action": ["ec2:CreateVpc", "ec2:DescribeVpcs", ...],
        "Resource": "*"
      }
    ]
  }
}
```

### 3. Validator Script (Python)
```python
#!/usr/bin/env python3
"""VPC Deployment Validator"""

result = [
    {"weightage": 0.33, "name": "VPC exists", "status": False},
    {"weightage": 0.33, "name": "CIDR correct", "status": False},
    {"weightage": 0.34, "name": "Subnet exists", "status": False}
]

# Validation logic using boto3
...
```

### 4. Test Cases (JavaScript)
```javascript
const { EC2Client, DescribeVpcsCommand } = require('@aws-sdk/client-ec2');

async function validateVPC() {
    const ec2 = new EC2Client({ region: REGION_NAME, credentials });
    // Test logic
}
```

## 🗄️ Database Schema

### Tables

#### aws_templates
Stores reusable assessment templates
```sql
- id: INTEGER PRIMARY KEY
- template_id: TEXT UNIQUE
- service_type: TEXT
- category: TEXT
- name: TEXT
- description: TEXT
- specifications: JSON
- created_at: TIMESTAMP
```

#### aws_deployments
Stores generated deployments
```sql
- id: INTEGER PRIMARY KEY
- deployment_id: TEXT UNIQUE
- service_type: TEXT
- specifications: JSON
- task_description: TEXT
- policy_json: TEXT
- validator_script: TEXT
- test_cases: TEXT
- metadata: JSON
- created_at: TIMESTAMP
```

#### aws_scenarios
Stores multi-service scenarios
```sql
- id: INTEGER PRIMARY KEY
- scenario_id: TEXT UNIQUE
- name: TEXT
- description: TEXT
- services: JSON
- requirements: JSON
- created_at: TIMESTAMP
```

## 🎨 Streamlit Interfaces

### Main Interface (aws_app.py)
- Single service deployment
- Multi-service scenarios
- Service catalog browser
- Download packages

### Advanced Interface (aws_autogen_app.py)
- Agent management dashboard
- Template library with CRUD
- Batch generation from CSV
- Analytics and statistics
- Database administration

## 📊 API Reference

### AWSAutoGenOrchestrator

```python
class AWSAutoGenOrchestrator:
    def generate_single_service(service_type: str, specifications: dict) -> dict
    def generate_scenario(name: str, description: str, requirements: dict) -> dict
    def export_deployment(deployment: dict, output_dir: str) -> dict
    def export_scenario(scenario: dict, output_dir: str) -> dict
    def list_available_services() -> dict
    def validate_specifications(service_type: str, specs: dict) -> dict
    def get_agent_info() -> dict
```

### AWSAssessmentDatabase

```python
class AWSAssessmentDatabase:
    def save_template(service_type: str, category: str, name: str, 
                     description: str, specifications: dict) -> str
    def get_template(template_id: str) -> dict
    def list_templates(service_type: str, category: str) -> list
    
    def save_deployment(deployment_data: dict) -> str
    def get_deployment(deployment_id: str) -> dict
    def list_deployments(limit: int) -> list
    
    def save_scenario(name: str, description: str, services: list,
                     requirements: dict) -> str
    def get_scenario(scenario_id: str) -> dict
    def list_scenarios() -> list
    
    def get_statistics() -> dict
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Database
DATABASE_PATH=aws_assessments.db

# AWS Configuration (for validation)
AWS_DEFAULT_REGION=us-east-2
AWS_PROFILE=default

# Export Settings
EXPORT_FORMAT=ZIP
INCLUDE_METADATA=true
```

## 🧪 Testing

```bash
# Test core system
python backend/aws_autogen_core.py

# Test agents
python backend/aws_autogen_agents.py

# Test orchestrator
python backend/aws_autogen_orchestrator.py

# Test database
python backend/aws_database_manager.py
```

## 📈 Performance

- **Generation Time**: < 1 second per service
- **Batch Processing**: ~100 assessments/minute
- **Database**: SQLite (supports thousands of templates)
- **Memory Usage**: < 100MB typical

## 🔒 Security Considerations

1. **IAM Policies**: Generated policies use least-privilege principles
2. **Credentials**: Never store AWS credentials in the database
3. **Validation**: All inputs are validated before processing
4. **Export**: Sanitize file paths to prevent directory traversal

## 🛣️ Roadmap

- [ ] CloudFormation template generation
- [ ] Terraform module generation
- [ ] Cost estimation integration
- [ ] Compliance checking (CIS, NIST)
- [ ] Multi-region deployment support
- [ ] Custom validator templates
- [ ] REST API interface
- [ ] Docker containerization

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues and questions:
- Create an issue on GitHub
- Email: support@example.com

## 🙏 Acknowledgments

Built with:
- Streamlit for UI
- SQLite for persistence
- AWS SDK for validation
- Python 3.9+

---

**Version**: 1.0.0  
**Last Updated**: January 2026  
**Status**: ✅ Production Ready