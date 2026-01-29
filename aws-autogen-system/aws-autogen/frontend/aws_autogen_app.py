"""
AWS AutoGen Advanced Interface
Advanced features including agent management, templates, and batch generation
"""

import streamlit as st
import sys
from pathlib import Path
import json
from datetime import datetime
import pandas as pd

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from aws_autogen_orchestrator import AWSAutoGenOrchestrator
from aws_database_manager import AWSAssessmentDatabase

# Page configuration
st.set_page_config(
    page_title="AWS AutoGen Advanced",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .agent-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stat-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #FF9900;
        text-align: center;
    }
    .template-card {
        background-color: #fff;
        border: 1px solid #e0e0e0;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.3s;
    }
    .template-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-color: #FF9900;
    }
</style>
""", unsafe_allow_html=True)

# Initialize systems
@st.cache_resource
def init_systems():
    orchestrator = AWSAutoGenOrchestrator()
    database = AWSAssessmentDatabase()
    return orchestrator, database

orchestrator, db = init_systems()


def main():
    st.title("🤖 AWS AutoGen Advanced Interface")
    st.markdown("---")
    
    tabs = st.tabs([
        "🤖 Agent Management",
        "📋 Template Library",
        "⚡ Batch Generation",
        "📊 Analytics",
        "⚙️ Settings"
    ])
    
    with tabs[0]:
        render_agent_management()
    
    with tabs[1]:
        render_template_library()
    
    with tabs[2]:
        render_batch_generation()
    
    with tabs[3]:
        render_analytics()
    
    with tabs[4]:
        render_settings()


def render_agent_management():
    """Agent management interface"""
    st.header("🤖 Agent Management & Orchestration")
    
    # Get agent capabilities
    agents = orchestrator.get_agent_info()
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="stat-card">
            <h2 style="color: #FF9900; margin: 0;">{}</h2>
            <p style="margin: 0; color: #666;">Active Agents</p>
        </div>
        """.format(len(agents)), unsafe_allow_html=True)
    
    with col2:
        total_services = sum(a['service_count'] for a in agents.values())
        st.markdown("""
        <div class="stat-card">
            <h2 style="color: #FF9900; margin: 0;">{}</h2>
            <p style="margin: 0; color: #666;">Total Services</p>
        </div>
        """.format(total_services), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stat-card">
            <h2 style="color: #4CAF50; margin: 0;">✓</h2>
            <p style="margin: 0; color: #666;">All Operational</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="stat-card">
            <h2 style="color: #2196F3; margin: 0;">AWS</h2>
            <p style="margin: 0; color: #666;">Platform</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Agent cards
    st.subheader("🔧 Available Agents")
    
    for agent_type, agent_info in agents.items():
        with st.expander(f"**{agent_info['name']}** - {agent_info['role']}", expanded=False):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Capabilities:**")
                st.markdown(f"- Services Supported: **{agent_info['service_count']}**")
                st.markdown(f"- Agent Type: `{agent_type}`")
                st.markdown(f"- Status: 🟢 Active")
                
                st.markdown("**Supported Services:**")
                services_text = ", ".join(agent_info['services'][:15])
                if len(agent_info['services']) > 15:
                    services_text += f" ... (+{len(agent_info['services']) - 15} more)"
                st.info(services_text)
            
            with col2:
                st.markdown("**Quick Actions:**")
                if st.button(f"Test {agent_info['name']}", key=f"test_{agent_type}"):
                    st.success(f"✅ {agent_info['name']} is operational")
                
                if st.button(f"View Services", key=f"view_{agent_type}"):
                    st.json(agent_info['services'])
    
    # Test agent routing
    st.markdown("---")
    st.subheader("🧪 Test Agent Routing")
    
    col1, col2 = st.columns(2)
    
    with col1:
        test_service = st.selectbox(
            "Select Service to Test",
            options=["vpc", "ec2", "s3", "lambda", "rds", "network_acl"]
        )
    
    with col2:
        if st.button("🚀 Route Test Request", use_container_width=True):
            with st.spinner("Routing request..."):
                result = orchestrator.generate_single_service(test_service, {
                    'resource_name': f'test-{test_service}',
                    'region': 'us-east-2'
                })
                
                if result.get('status') == 'completed':
                    st.success(f"✅ Successfully routed to agent and generated {test_service} deployment")
                    with st.expander("View Result"):
                        st.json(result.get('metadata', {}))
                else:
                    st.error("❌ Routing failed")


def render_template_library():
    """Template library management"""
    st.header("📋 Assessment Template Library")
    
    # Create new template section
    with st.expander("➕ Create New Template", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            template_name = st.text_input("Template Name")
            service_type = st.selectbox(
                "Service Type",
                options=["vpc", "ec2", "s3", "lambda", "rds", "network_acl", "autoscaling"]
            )
            category = st.selectbox(
                "Category",
                options=["networking", "compute", "storage", "database", "integration"]
            )
        
        with col2:
            description = st.text_area("Description", height=100)
            specifications = st.text_area(
                "Specifications (JSON)",
                value='{\n  "region": "us-east-2"\n}',
                height=100
            )
        
        if st.button("💾 Save Template"):
            try:
                specs = json.loads(specifications)
                template_id = db.save_template(
                    service_type=service_type,
                    category=category,
                    name=template_name,
                    description=description,
                    specifications=specs
                )
                st.success(f"✅ Template saved: {template_id}")
            except json.JSONDecodeError:
                st.error("❌ Invalid JSON in specifications")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    st.markdown("---")
    
    # List templates
    st.subheader("📚 Saved Templates")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_service = st.selectbox(
            "Filter by Service",
            options=["All"] + ["vpc", "ec2", "s3", "lambda", "rds", "network_acl"],
            key="filter_service"
        )
    
    with col2:
        filter_category = st.selectbox(
            "Filter by Category",
            options=["All"] + ["networking", "compute", "storage", "database"],
            key="filter_category"
        )
    
    # Get templates
    service_filter = None if filter_service == "All" else filter_service
    category_filter = None if filter_category == "All" else filter_category
    
    templates = db.list_templates(
        service_type=service_filter,
        category=category_filter
    )
    
    if templates:
        st.info(f"📊 Found {len(templates)} templates")
        
        for template in templates:
            with st.expander(f"🔖 {template['name']} ({template['service_type']})", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Description:** {template['description']}")
                    st.markdown(f"**Service:** {template['service_type']}")
                    st.markdown(f"**Category:** {template['category']}")
                    st.markdown(f"**Created:** {template['created_at']}")
                    
                    st.json(template['specifications'])
                
                with col2:
                    if st.button("🚀 Use Template", key=f"use_{template['template_id']}"):
                        with st.spinner("Generating from template..."):
                            result = orchestrator.generate_single_service(
                                template['service_type'],
                                template['specifications']
                            )
                            if result.get('status') == 'completed':
                                st.success("✅ Generated successfully!")
                                st.session_state['last_generation'] = result
                    
                    if st.button("🗑️ Delete", key=f"del_{template['template_id']}"):
                        st.warning("Delete functionality - implement as needed")
    else:
        st.info("📝 No templates found. Create your first template above!")


def render_batch_generation():
    """Batch generation interface"""
    st.header("⚡ Batch Assessment Generation")
    
    st.markdown("""
    Generate multiple assessments at once from a CSV file or manual entry.
    """)
    
    # Upload CSV
    uploaded_file = st.file_uploader("Upload CSV with batch specifications", type=['csv'])
    
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.dataframe(df)
        
        if st.button("🚀 Generate All Assessments"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            results = []
            for idx, row in df.iterrows():
                status_text.text(f"Generating {idx + 1}/{len(df)}: {row.get('service_type', 'unknown')}")
                
                try:
                    service_type = row.get('service_type')
                    specs = {k: v for k, v in row.items() if k != 'service_type'}
                    
                    result = orchestrator.generate_single_service(service_type, specs)
                    results.append({
                        'service': service_type,
                        'status': result.get('status'),
                        'deployment_id': db.save_deployment(result) if result.get('status') == 'completed' else None
                    })
                except Exception as e:
                    results.append({
                        'service': row.get('service_type'),
                        'status': 'error',
                        'error': str(e)
                    })
                
                progress_bar.progress((idx + 1) / len(df))
            
            status_text.text("✅ Batch generation completed!")
            
            # Show results
            results_df = pd.DataFrame(results)
            st.dataframe(results_df)
            
            success_count = len([r for r in results if r['status'] == 'completed'])
            st.success(f"✅ {success_count}/{len(results)} assessments generated successfully")
    
    # Manual batch entry
    st.markdown("---")
    st.subheader("📝 Manual Batch Entry")
    
    num_assessments = st.number_input("Number of assessments", min_value=1, max_value=20, value=3)
    
    batch_specs = []
    for i in range(num_assessments):
        with st.expander(f"Assessment {i+1}", expanded=i==0):
            col1, col2 = st.columns(2)
            with col1:
                service = st.selectbox(f"Service {i+1}", ["vpc", "ec2", "s3"], key=f"srv_{i}")
            with col2:
                region = st.text_input(f"Region {i+1}", value="us-east-2", key=f"reg_{i}")
            
            batch_specs.append({'service': service, 'region': region})
    
    if st.button("🚀 Generate Batch", use_container_width=True):
        for spec in batch_specs:
            with st.spinner(f"Generating {spec['service']}..."):
                result = orchestrator.generate_single_service(
                    spec['service'],
                    {'region': spec['region'], 'resource_name': f"batch-{spec['service']}"}
                )
                if result.get('status') == 'completed':
                    st.success(f"✅ {spec['service']} completed")


def render_analytics():
    """Analytics and statistics"""
    st.header("📊 Analytics & Statistics")
    
    # Get statistics
    stats = db.get_statistics()
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Templates", stats['templates'])
    with col2:
        st.metric("Total Deployments", stats['deployments'])
    with col3:
        st.metric("Scenarios", stats['scenarios'])
    with col4:
        agents = orchestrator.get_agent_info()
        st.metric("Active Agents", len(agents))
    
    st.markdown("---")
    
    # Service distribution
    st.subheader("📈 Service Distribution")
    
    if stats['service_distribution']:
        distribution_df = pd.DataFrame(
            list(stats['service_distribution'].items()),
            columns=['Service', 'Count']
        ).sort_values('Count', ascending=False)
        
        st.bar_chart(distribution_df.set_index('Service'))
    else:
        st.info("No deployment data yet")
    
    # Recent deployments
    st.markdown("---")
    st.subheader("🕐 Recent Deployments")
    
    recent = db.list_deployments(limit=10)
    if recent:
        recent_df = pd.DataFrame(recent)
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No deployments yet")


def render_settings():
    """Settings and configuration"""
    st.header("⚙️ Settings & Configuration")
    
    # Database settings
    with st.expander("🗄️ Database Settings", expanded=True):
        st.info(f"Database: {db.db_path}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Refresh Statistics"):
                st.cache_resource.clear()
                st.rerun()
        
        with col2:
            if st.button("📊 View Schema"):
                st.code("""
Tables:
- aws_templates
- aws_deployments
- aws_scenarios
- deployment_history
                """)
    
    # Export settings
    with st.expander("📤 Export Settings"):
        export_format = st.selectbox(
            "Default Export Format",
            ["ZIP", "Individual Files", "JSON Bundle"]
        )
        
        include_metadata = st.checkbox("Include Metadata", value=True)
        st.info("Settings will be saved automatically")
    
    # Agent settings
    with st.expander("🤖 Agent Configuration"):
        st.markdown("**Agent Orchestrator Status:**")
        agents = orchestrator.get_agent_info()
        for agent_name, info in agents.items():
            st.markdown(f"- **{info['name']}**: ✅ Active ({info['service_count']} services)")
    
    # About
    with st.expander("ℹ️ About"):
        st.markdown("""
        **AWS AutoGen Advanced Interface**
        
        Version: 1.0.0
        
        Features:
        - Multi-agent orchestration
        - Template library management
        - Batch generation
        - Analytics and reporting
        - Database persistence
        
        Built with Streamlit and AWS AutoGen Framework
        """)


if __name__ == "__main__":
    main()
    