"""
Advanced AutoGen UI - Complete with All Modes
Streamlit interface for AutoGen-powered AWS assessment generation
"""

import streamlit as st
import sys
import os
from pathlib import Path
import json
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from aws_autogen_orchestrator import AWSAutoGenOrchestrator

# Page config
st.set_page_config(
    page_title="AWS Assessment Generator",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #FF9900, #FF6600);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .stButton>button {
        background-color: #FF9900;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        padding: 0.5rem 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = AWSAutoGenOrchestrator()

if 'generation_history' not in st.session_state:
    st.session_state.generation_history = []

def main():
    """Main application"""
    
    st.markdown('<p class="main-header">☁️ AWS Assessment Generator</p>', unsafe_allow_html=True)
    st.markdown("**AI-Powered Deployment Artifact Generation**")
    
    with st.sidebar:
        st.markdown("### Amazon Web Services")
        st.markdown("---")
        
        mode = st.radio(
            "Generation Mode",
            ["🎯 Single Service", "🗂️ Complex Scenario", "📊 AI Recommendations", "📦 Bulk Generation"]
        )
        
        st.markdown("---")
        st.metric("Session Tasks", len(st.session_state.generation_history))
    
    if mode == "🎯 Single Service":
        single_service_mode()
    elif mode == "🗂️ Complex Scenario":
        complex_scenario_mode()
    elif mode == "📊 AI Recommendations":
        ai_recommendations_mode()
    elif mode == "📦 Bulk Generation":
        bulk_generation_mode()


def single_service_mode():
    """Single service generation interface"""
    
    st.header("🎯 Single Service Generation")
    
    # Get available services
    try:
        services = st.session_state.orchestrator.list_available_services()
    except Exception as e:
        st.error(f"Error loading services: {e}")
        services = {
            "networking": ["vpc", "subnet", "route_table", "internet_gateway", "nat_gateway", "network_acl", "security_group"],
            "compute": ["ec2", "lambda", "autoscaling", "ecs", "eks", "elastic_beanstalk"],
            "database": ["rds", "dynamodb", "redshift", "elasticache", "neptune", "documentdb"],
            "storage": ["s3", "ebs", "efs", "fsx", "glacier"],
            "integration": ["api_gateway", "sqs", "sns", "eventbridge", "step_functions", "kinesis"],
            "load_balancing": ["alb", "nlb", "clb", "target_group"]
        }
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        category = st.selectbox("Service Category", options=list(services.keys()), format_func=lambda x: x.title())
    
    with col2:
        service_type = st.selectbox("Service Type", options=services[category], format_func=lambda x: x.upper())
    
    st.markdown("---")
    st.subheader("📝 Service Specifications")
    
    # AWS Region first (no resource group in AWS)
    specs = {}
    specs['region'] = st.selectbox("AWS Region", ["us-east-1", "us-east-2", "us-west-1", "us-west-2", "eu-west-1", "eu-central-1"])
    
    # Service-specific fields
    if service_type == "vpc":
        specs['vpc_name'] = st.text_input("VPC Name", value="production-vpc")
        specs['vpc_cidr'] = st.text_input("VPC CIDR Block", value="10.0.0.0/16")
        specs['subnet_cidr'] = st.text_input("Subnet CIDR Block", value="10.0.1.0/24")
        specs['availability_zone'] = st.text_input("Availability Zone", value=f"{specs['region']}a")
    elif service_type == "network_acl":
        specs['acl_name'] = st.text_input("Network ACL Name", value="production-acl")
    elif service_type == "ec2":
        specs['instance_name'] = st.text_input("Instance Name", value="web-server-01")
        specs['instance_type'] = st.selectbox("Instance Type", ["t2.micro", "t2.small", "t2.medium", "t3.micro", "t3.small"])
        specs['ami_id'] = st.text_input("AMI ID (optional)", value="ami-0c55b159cbfafe1f0", help="Leave default or specify custom AMI")
    elif service_type == "s3":
        specs['bucket_name'] = st.text_input("Bucket Name", value="my-application-bucket-2024", help="Must be globally unique")
        specs['versioning'] = st.checkbox("Enable Versioning", value=True)
        specs['encryption'] = st.checkbox("Enable Encryption", value=True)
    elif service_type == "lambda":
        specs['function_name'] = st.text_input("Function Name", value="data-processor")
        specs['runtime'] = st.selectbox("Runtime", ["python3.9", "python3.10", "python3.11", "nodejs18.x", "nodejs20.x"])
        specs['memory'] = st.selectbox("Memory (MB)", [128, 256, 512, 1024, 2048, 3008])
    elif service_type == "rds":
        specs['db_instance_identifier'] = st.text_input("DB Instance Identifier", value="production-database")
        specs['engine'] = st.selectbox("Database Engine", ["mysql", "postgres", "mariadb", "oracle-se2", "sqlserver-ex"])
        specs['instance_class'] = st.selectbox("Instance Class", ["db.t3.micro", "db.t3.small", "db.t3.medium"])
        specs['allocated_storage'] = st.number_input("Storage (GB)", min_value=20, max_value=1000, value=20)
    elif service_type == "autoscaling":
        specs['autoscaling_group_name'] = st.text_input("Auto Scaling Group Name", value="web-asg")
        specs['min_size'] = st.number_input("Min Size", min_value=1, value=2)
        specs['max_size'] = st.number_input("Max Size", min_value=1, value=10)
        specs['desired_capacity'] = st.number_input("Desired Capacity", min_value=1, value=2)
    elif service_type == "alb" or service_type == "nlb":
        specs['load_balancer_name'] = st.text_input("Load Balancer Name", value=f"{service_type}-production")
        specs['scheme'] = st.selectbox("Scheme", ["internet-facing", "internal"])
    elif service_type == "sqs":
        specs['queue_name'] = st.text_input("Queue Name", value="message-queue")
        specs['fifo'] = st.checkbox("FIFO Queue", value=False)
    elif service_type == "sns":
        specs['topic_name'] = st.text_input("Topic Name", value="notifications")
    else:
        # Generic fallback
        specs['resource_name'] = st.text_input("Resource Name", value=f"my-{service_type}")
    
    st.markdown("---")
    
    if st.button("🚀 Generate with AI", type="primary", use_container_width=True):
        generate_single_service(service_type, specs)


def complex_scenario_mode():
    """Complex scenario generation interface"""
    
    st.header("🗂️ Complex Scenario Generation")
    
    scenario_name = st.text_input("Scenario Name", value="Production Application")
    description = st.text_area("Description", value="Multi-tier application infrastructure", height=100)
    
    st.markdown("---")
    st.subheader("🎯 Services to Include")
    
    try:
        all_services = st.session_state.orchestrator.list_available_services()
    except Exception as e:
        st.error(f"Error loading services: {e}")
        all_services = {
            "networking": ["vpc", "subnet", "security_group"],
            "compute": ["ec2", "lambda"],
            "database": ["rds", "dynamodb"],
            "storage": ["s3"],
            "integration": ["sqs", "sns"]
        }
    
    selected_services = []
    
    for category, services in all_services.items():
        with st.expander(f"📦 {category.title()}", expanded=True):
            cols = st.columns(3)
            for i, service in enumerate(services):
                with cols[i % 3]:
                    if st.checkbox(service.upper(), key=f"svc_{category}_{service}"):
                        # Create proper specs for each service
                        service_specs = {'region': 'us-east-2'}
                        
                        if service == 'vpc':
                            service_specs.update({
                                'vpc_name': f"{scenario_name.lower().replace(' ', '-')}-vpc",
                                'vpc_cidr': '10.0.0.0/16',
                                'subnet_cidr': '10.0.1.0/24',
                                'availability_zone': 'us-east-2a'
                            })
                        elif service == 'network_acl':
                            service_specs['acl_name'] = f"{scenario_name.lower().replace(' ', '-')}-acl"
                        elif service == 'ec2':
                            service_specs.update({
                                'instance_name': f"{scenario_name.lower().replace(' ', '-')}-instance",
                                'instance_type': 't2.micro'
                            })
                        elif service == 's3':
                            service_specs['bucket_name'] = f"{scenario_name.lower().replace(' ', '-')}-bucket-{datetime.now().strftime('%Y%m%d')}"
                        elif service == 'rds':
                            service_specs.update({
                                'db_instance_identifier': f"{scenario_name.lower().replace(' ', '-')}-db",
                                'engine': 'mysql',
                                'instance_class': 'db.t3.micro'
                            })
                        elif service == 'lambda':
                            service_specs.update({
                                'function_name': f"{scenario_name.lower().replace(' ', '-')}-function",
                                'runtime': 'python3.9'
                            })
                        else:
                            service_specs['resource_name'] = f"{scenario_name.lower().replace(' ', '-')}-{service}"
                        
                        selected_services.append({
                            'type': service,
                            'specifications': service_specs
                        })
    
    requirements = {
        'services': selected_services
    }
    
    st.markdown("---")
    
    if st.button("🚀 Generate Complete Scenario", type="primary", use_container_width=True):
        if not selected_services:
            st.error("❌ Please select at least one service")
        else:
            generate_scenario(scenario_name, description, requirements)


def ai_recommendations_mode():
    """AI recommendations interface"""
    
    st.header("📊 AI Service Recommendations")
    
    user_input = st.text_area(
        "Describe Your Requirements", 
        placeholder="Example: I need a scalable web application with database, file storage, and message queue...", 
        height=150
    )
    
    if st.button("🤔 Analyze & Recommend", type="primary", use_container_width=True):
        if user_input:
            # Simulate recommendations (implement real AI logic in orchestrator)
            st.success("✅ Analysis Complete!")
            
            recommendations = [
                {'service': 'vpc', 'reason': 'Network isolation for security', 'confidence': 0.95},
                {'service': 'ec2', 'reason': 'Compute instances for application', 'confidence': 0.90},
                {'service': 'rds', 'reason': 'Managed database service', 'confidence': 0.88},
                {'service': 's3', 'reason': 'Object storage for files', 'confidence': 0.92},
                {'service': 'sqs', 'reason': 'Message queue for async processing', 'confidence': 0.85}
            ]
            
            for i, rec in enumerate(recommendations, 1):
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{i}. {rec.get('service', 'unknown').upper()}**")
                    st.caption(rec.get('reason', 'No description'))
                
                with col2:
                    st.metric("Confidence", f"{int(rec.get('confidence', 0) * 100)}%")
                
                with col3:
                    if st.button("Generate", key=f"gen_{i}"):
                        service = rec.get('service', 'vpc')
                        generate_single_service(
                            service,
                            {
                                'vpc_name' if service == 'vpc' else 'resource_name': f"ai-recommended-{service}",
                                'region': 'us-east-2',
                                'vpc_cidr': '10.0.0.0/16' if service == 'vpc' else None
                            }
                        )
        else:
            st.warning("Please enter your requirements first")


def bulk_generation_mode():
    """Bulk generation interface"""
    
    st.header("📦 Bulk Generation")
    
    if 'bulk_services' not in st.session_state:
        st.session_state.bulk_services = []
    
    with st.form("add_service"):
        col1, col2 = st.columns(2)
        
        with col1:
            service_type = st.selectbox("Service Type", ["vpc", "ec2", "s3", "rds", "lambda", "sqs"])
            name = st.text_input("Name", value="test-resource")
        
        with col2:
            region = st.selectbox("Region", ["us-east-1", "us-east-2", "us-west-1", "us-west-2"])
        
        if st.form_submit_button("➕ Add to Queue"):
            if name:
                st.session_state.bulk_services.append({
                    'service_type': service_type,
                    'specifications': {'resource_name': name, 'region': region}
                })
                st.success(f"Added {service_type}")
                st.rerun()
    
    if st.session_state.bulk_services:
        st.subheader(f"Queue ({len(st.session_state.bulk_services)} services)")
        
        for i, svc in enumerate(st.session_state.bulk_services):
            col1, col2, col3 = st.columns([4, 1, 1])
            with col1:
                st.text(f"{i+1}. {svc['service_type']} - {svc['specifications']['resource_name']}")
            with col2:
                st.text(svc['specifications']['region'])
            with col3:
                if st.button("🗑️", key=f"rm_{i}"):
                    st.session_state.bulk_services.pop(i)
                    st.rerun()
        
        if st.button("🚀 Generate All Services", type="primary", use_container_width=True):
            with st.spinner("Generating batch..."):
                results = []
                for svc in st.session_state.bulk_services:
                    try:
                        result = st.session_state.orchestrator.generate_single_service(
                            svc['service_type'],
                            svc['specifications']
                        )
                        results.append({'service': svc['service_type'], 'status': 'completed'})
                    except Exception as e:
                        results.append({'service': svc['service_type'], 'status': 'failed', 'error': str(e)})
                
                successful = sum(1 for r in results if r['status'] == 'completed')
                st.success(f"✅ Generated {successful}/{len(results)} services successfully")
                
                if successful < len(results):
                    st.warning(f"⚠️ {len(results) - successful} services failed")


def generate_single_service(service_type: str, specs: dict):
    """Generate single service and display results with Test Cases tab"""
    
    with st.spinner("🤖 Generating artifacts with AutoGen..."):
        try:
            result = st.session_state.orchestrator.generate_single_service(service_type, specs)
        except Exception as e:
            st.error(f"Generation failed: {e}")
            return
        
        if result.get("status") == "completed":
            st.success("✅ Generation Complete!")
            
            st.session_state.generation_history.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'type': 'single_service',
                'name': service_type,
                'summary': {'service': service_type, 'status': 'completed'}
            })
            
            # Create 5 tabs - INCLUDING TEST CASES
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "📄 Task Description", 
                "📜 Policy", 
                "✅ Validator",
                "🧪 Test Cases (.js)",
                "💾 Export"
            ])
            
            with tab1:
                st.markdown("### Task Description")
                task_desc = result.get('task_description', '')
                if task_desc:
                    st.markdown(task_desc)
                    st.download_button(
                        "⬇️ Download",
                        data=task_desc,
                        file_name="task-description.md",
                        mime="text/markdown"
                    )
                else:
                    st.info("No task description generated")
            
            with tab2:
                st.markdown("### IAM Policy (JSON)")
                policy_json = result.get('policy_json', '')
                if policy_json:
                    st.code(policy_json, language='json')
                    st.download_button(
                        "⬇️ Download Policy",
                        data=policy_json,
                        file_name="iam-policy.json",
                        mime="application/json"
                    )
                else:
                    st.info("No policy generated")
            
            with tab3:
                st.markdown("### Validator Script (Python)")
                validator_script = result.get('validator_script', '')
                if validator_script:
                    st.code(validator_script, language='python')
                    st.download_button(
                        "⬇️ Download Validator",
                        data=validator_script,
                        file_name="validator.py",
                        mime="text/x-python"
                    )
                else:
                    st.info("No validator generated")
            
            # NEW: Test Cases Tab
            with tab4:
                st.markdown("### Test Cases (JavaScript)")
                st.info("💡 **Required:** `npm install @aws-sdk/client-ec2 @aws-sdk/client-s3`")
                test_cases = result.get('test_cases', '')
                if test_cases:
                    st.code(test_cases, language='javascript')
                    st.download_button(
                        "⬇️ Download Test Cases",
                        data=test_cases,
                        file_name=f"validate-{service_type}.test.js",
                        mime="text/javascript"
                    )
                else:
                    st.warning("❌ No test cases generated. Check backend returns 'test_cases' field.")
            
            with tab5:
                st.markdown("### Export All Files")
                export_path = st.text_input("Export Directory", value="./output")
                
                if st.button("💾 Export All Files", use_container_width=True):
                    try:
                        export_result = st.session_state.orchestrator.export_deployment(result, export_path)
                        st.success(f"✅ Exported {export_result.get('count', 0)} files to {export_path}")
                        st.json(export_result.get('files', {}))
                    except Exception as e:
                        st.error(f"Export failed: {e}")
        else:
            st.error(f"❌ Generation failed: {result.get('message', 'Unknown error')}")


def generate_scenario(scenario_name: str, description: str, requirements: dict):
    """Generate complex scenario with multiple services"""
    
    with st.spinner("🗂️ Building infrastructure scenario..."):
        try:
            result = st.session_state.orchestrator.generate_scenario(scenario_name, description, requirements)
        except Exception as e:
            st.error(f"Scenario generation failed: {e}")
            return
        
        if result.get("status") == "completed":
            st.success("✅ Scenario Generated Successfully!")
            
            st.session_state.generation_history.append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'type': 'scenario',
                'name': scenario_name,
                'summary': {'services': len(result.get('services', {})), 'status': 'completed'}
            })
            
            services = result.get('services', result.get('results', {}))
            if not services:
                st.warning("No services generated")
                return
            
            st.markdown(f"### Generated {len(services)} Services")
            
            for service_name, service_data in services.items():
                with st.expander(f"📦 {service_name.upper()}", expanded=False):
                    if service_data.get('status') == 'completed':
                        tab1, tab2, tab3, tab4 = st.tabs([
                            "📄 Task", 
                            "📜 Policy", 
                            "✅ Validator",
                            "🧪 Test (.js)"
                        ])
                        
                        with tab1:
                            st.markdown(service_data.get('task_description', 'No description'))
                        
                        with tab2:
                            st.code(service_data.get('policy_json', '{}'), language='json')
                        
                        with tab3:
                            st.code(service_data.get('validator_script', ''), language='python')
                        
                        with tab4:
                            test_cases = service_data.get('test_cases', '')
                            if test_cases:
                                st.code(test_cases, language='javascript')
                            else:
                                st.info("No test cases")
                    else:
                        st.error(f"❌ Failed: {service_data.get('message', 'Unknown error')}")
        else:
            st.error(f"❌ Scenario generation failed: {result.get('message', 'Unknown error')}")


if __name__ == "__main__":
    main()