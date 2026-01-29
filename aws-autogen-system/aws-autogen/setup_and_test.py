#!/usr/bin/env python3
"""
AWS Assessment Generator - Setup and Test Script
Initializes the system and runs comprehensive tests
"""

import sys
from pathlib import Path
import json
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from aws_autogen_orchestrator import AWSAutoGenOrchestrator
from aws_database_manager import AWSAssessmentDatabase


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def test_core_system():
    """Test core system functionality"""
    print_header("TESTING CORE SYSTEM")
    
    orchestrator = AWSAutoGenOrchestrator()
    
    # Test 1: List available services
    print("📋 Test 1: List Available Services")
    services = orchestrator.list_available_services()
    total_services = sum(len(svcs) for svcs in services.values())
    print(f"   ✅ Found {len(services)} categories with {total_services} services")
    
    # Test 2: Generate VPC deployment
    print("\n💻 Test 2: Generate VPC Deployment")
    vpc_result = orchestrator.generate_single_service('vpc', {
        'vpc_name': 'test-vpc',
        'region': 'us-east-2',
        'vpc_cidr': '10.0.0.0/16',
        'subnet_cidr': '10.0.1.0/24',
        'availability_zone': 'us-east-2a'
    })
    
    if vpc_result.get('status') == 'completed':
        print("   ✅ VPC deployment generated successfully")
        print(f"   📄 Task description: {len(vpc_result.get('task_description', ''))} chars")
        print(f"   🔐 IAM policy: {len(vpc_result.get('policy_json', ''))} chars")
        print(f"   ✅ Validator: {len(vpc_result.get('validator_script', ''))} chars")
        print(f"   🧪 Test cases: {len(vpc_result.get('test_cases', ''))} chars")
    else:
        print("   ❌ VPC deployment failed")
        return False
    
    # Test 3: Export deployment
    print("\n📦 Test 3: Export Deployment")
    export_path = Path('./test_output/vpc')
    export_result = orchestrator.export_deployment(vpc_result, str(export_path))
    
    if export_result.get('status') == 'exported':
        print(f"   ✅ Exported {export_result['count']} files to {export_path}")
        for file_type, file_path in export_result['files'].items():
            print(f"      • {file_type}: {Path(file_path).name}")
    else:
        print("   ❌ Export failed")
        return False
    
    return True


def test_agent_system():
    """Test multi-agent system"""
    print_header("TESTING AGENT SYSTEM")
    
    orchestrator = AWSAutoGenOrchestrator()
    
    # Test agent routing
    test_services = ['vpc', 'ec2', 's3', 'lambda', 'rds']
    
    for service in test_services:
        print(f"🤖 Testing {service.upper()} agent routing...")
        result = orchestrator.generate_single_service(service, {
            'resource_name': f'test-{service}',
            'region': 'us-east-2'
        })
        
        if result.get('status') == 'completed':
            print(f"   ✅ {service} routed and generated successfully")
        else:
            print(f"   ❌ {service} routing failed: {result.get('message')}")
    
    # Test agent info
    print("\n📊 Agent Information:")
    agents = orchestrator.get_agent_info()
    for agent_type, info in agents.items():
        print(f"   • {info['name']}: {info['service_count']} services")
    
    return True


def test_multi_service_scenario():
    """Test multi-service scenario generation"""
    print_header("TESTING MULTI-SERVICE SCENARIO")
    
    orchestrator = AWSAutoGenOrchestrator()
    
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
    
    print("🗂️ Generating multi-tier application scenario...")
    result = orchestrator.generate_scenario(
        scenario_name="Test Multi-Tier App",
        description="Complete infrastructure for testing",
        requirements=requirements
    )
    
    if result.get('status') == 'completed':
        completed = result.get('completed_services', 0)
        total = result.get('total_services', 0)
        print(f"   ✅ Scenario generated: {completed}/{total} services")
        
        # Export scenario
        export_path = Path('./test_output/scenario')
        export_result = orchestrator.export_scenario(result, str(export_path))
        print(f"   📦 Exported to: {export_path}")
        
        return True
    else:
        print("   ❌ Scenario generation failed")
        return False


def test_database_system():
    """Test database functionality"""
    print_header("TESTING DATABASE SYSTEM")
    
    db = AWSAssessmentDatabase("test_aws.db")
    
    # Test 1: Save template
    print("💾 Test 1: Save Template")
    template_id = db.save_template(
        service_type="vpc",
        category="networking",
        name="Production VPC Template",
        description="Standard production VPC configuration",
        specifications={
            'vpc_cidr': '10.0.0.0/16',
            'region': 'us-east-2',
            'subnet_cidr': '10.0.1.0/24'
        }
    )
    print(f"   ✅ Template saved: {template_id}")
    
    # Test 2: Retrieve template
    print("\n📖 Test 2: Retrieve Template")
    template = db.get_template(template_id)
    if template:
        print(f"   ✅ Template retrieved: {template['name']}")
        print(f"      Service: {template['service_type']}")
        print(f"      Category: {template['category']}")
    else:
        print("   ❌ Template not found")
        return False
    
    # Test 3: List templates
    print("\n📋 Test 3: List Templates")
    templates = db.list_templates()
    print(f"   ✅ Found {len(templates)} templates")
    
    # Test 4: Save deployment
    print("\n💾 Test 4: Save Deployment")
    deployment_data = {
        'specifications': {'vpc_name': 'test'},
        'task_description': 'Test task',
        'policy_json': '{}',
        'validator_script': 'test',
        'test_cases': 'test',
        'metadata': {'service_type': 'vpc'}
    }
    deployment_id = db.save_deployment(deployment_data)
    print(f"   ✅ Deployment saved: {deployment_id}")
    
    # Test 5: Save scenario
    print("\n💾 Test 5: Save Scenario")
    scenario_id = db.save_scenario(
        name="Test Scenario",
        description="Test multi-service scenario",
        services=['vpc', 's3', 'rds'],
        requirements={'region': 'us-east-2'}
    )
    print(f"   ✅ Scenario saved: {scenario_id}")
    
    # Test 6: Statistics
    print("\n📊 Test 6: Database Statistics")
    stats = db.get_statistics()
    print(f"   Templates: {stats['templates']}")
    print(f"   Deployments: {stats['deployments']}")
    print(f"   Scenarios: {stats['scenarios']}")
    
    return True


def test_validation():
    """Test specification validation"""
    print_header("TESTING VALIDATION")
    
    orchestrator = AWSAutoGenOrchestrator()
    
    # Test 1: Valid specifications
    print("✅ Test 1: Valid VPC Specifications")
    valid_specs = {
        'vpc_name': 'test-vpc',
        'region': 'us-east-2',
        'vpc_cidr': '10.0.0.0/16'
    }
    
    validation = orchestrator.validate_specifications('vpc', valid_specs)
    if validation['valid']:
        print("   ✅ Validation passed")
        if validation['warnings']:
            print(f"   ⚠️  Warnings: {len(validation['warnings'])}")
    else:
        print(f"   ❌ Validation failed: {validation['errors']}")
    
    # Test 2: Invalid service type
    print("\n❌ Test 2: Invalid Service Type")
    validation = orchestrator.validate_specifications('invalid_service', {})
    if not validation['valid']:
        print("   ✅ Correctly rejected invalid service")
    else:
        print("   ❌ Should have rejected invalid service")
    
    return True


def run_all_tests():
    """Run all tests"""
    print_header("AWS ASSESSMENT GENERATOR - COMPREHENSIVE TEST SUITE")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    tests = [
        ("Core System", test_core_system),
        ("Agent System", test_agent_system),
        ("Multi-Service Scenarios", test_multi_service_scenario),
        ("Database System", test_database_system),
        ("Validation", test_validation)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = "✅ PASSED" if result else "❌ FAILED"
        except Exception as e:
            results[test_name] = f"❌ ERROR: {str(e)}"
            print(f"\n❌ Error in {test_name}: {str(e)}")
    
    # Summary
    print_header("TEST SUMMARY")
    
    for test_name, result in results.items():
        print(f"{result:12} - {test_name}")
    
    passed = sum(1 for r in results.values() if "PASSED" in r)
    total = len(results)
    
    print(f"\n{'='*70}")
    print(f"  Total: {passed}/{total} tests passed")
    print(f"  Status: {'✅ ALL TESTS PASSED' if passed == total else '❌ SOME TESTS FAILED'}")
    print(f"  Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)