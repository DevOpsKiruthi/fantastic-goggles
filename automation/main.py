"""
Main Entry Point - Simple test version
"""

import asyncio
from config import Config
from database import Database


async def main():
    """Main function"""
    print("="*80)
    print("🚀 Azure AutoGen System - Test")
    print("="*80)
    
    # Test 1: Config
    print("\n1. Testing Config...")
    try:
        Config.validate()
        client = Config.get_model_client()
        print("✅ Config OK")
    except Exception as e:
        print(f"❌ Config error: {e}")
        return
    
    # Test 2: Database
    print("\n2. Testing Database...")
    try:
        db = Database()
        template = db.get_template("function")
        if template:
            print(f"✅ Database OK - Found template: {template['service_type']}")
        else:
            print("⚠️ No template found, but database works")
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    print("\n" + "="*80)
    print("✅ System Ready!")
    print("="*80)
    print("\nNext steps:")
    print("  1. Create files: question_generator.py, policy_generator.py, etc.")
    print("  2. Run: python orchestrator.py")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(main())
