"""
AWS Database Manager
Manages storage and retrieval of AWS assessment templates and deployments
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import hashlib


class AWSAssessmentDatabase:
    """Database manager for AWS assessments"""
    
    def __init__(self, db_path: str = "aws_assessments.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Templates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aws_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id TEXT UNIQUE NOT NULL,
                service_type TEXT NOT NULL,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                specifications JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Deployments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aws_deployments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deployment_id TEXT UNIQUE NOT NULL,
                service_type TEXT NOT NULL,
                specifications JSON,
                task_description TEXT,
                policy_json TEXT,
                validator_script TEXT,
                test_cases TEXT,
                metadata JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        # Scenarios table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aws_scenarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scenario_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                services JSON,
                requirements JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Deployment history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS deployment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deployment_id TEXT NOT NULL,
                action TEXT NOT NULL,
                user_id TEXT,
                details JSON,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (deployment_id) REFERENCES aws_deployments(deployment_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")
    
    def generate_id(self, prefix: str, data: dict) -> str:
        """Generate unique ID based on data"""
        hash_input = json.dumps(data, sort_keys=True)
        hash_value = hashlib.md5(hash_input.encode()).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d")
        return f"{prefix}_{timestamp}_{hash_value}"
    
    # Template Management
    def save_template(self, service_type: str, category: str, name: str,
                     description: str, specifications: dict) -> str:
        """Save assessment template"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        template_id = self.generate_id("tpl", {
            "service_type": service_type,
            "name": name
        })
        
        try:
            cursor.execute('''
                INSERT INTO aws_templates 
                (template_id, service_type, category, name, description, specifications)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                template_id,
                service_type,
                category,
                name,
                description,
                json.dumps(specifications)
            ))
            
            conn.commit()
            print(f"✅ Template saved: {template_id}")
            return template_id
            
        except sqlite3.IntegrityError:
            # Template already exists, update it
            cursor.execute('''
                UPDATE aws_templates
                SET description = ?, specifications = ?, updated_at = CURRENT_TIMESTAMP
                WHERE template_id = ?
            ''', (description, json.dumps(specifications), template_id))
            conn.commit()
            print(f"✅ Template updated: {template_id}")
            return template_id
        
        finally:
            conn.close()
    
    def get_template(self, template_id: str) -> Optional[Dict]:
        """Get template by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM aws_templates WHERE template_id = ? AND active = 1
        ''', (template_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "template_id": row[1],
                "service_type": row[2],
                "category": row[3],
                "name": row[4],
                "description": row[5],
                "specifications": json.loads(row[6]),
                "created_at": row[7],
                "updated_at": row[8],
                "active": row[9]
            }
        return None
    
    def list_templates(self, service_type: Optional[str] = None,
                       category: Optional[str] = None) -> List[Dict]:
        """List all templates with optional filtering"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM aws_templates WHERE active = 1"
        params = []
        
        if service_type:
            query += " AND service_type = ?"
            params.append(service_type)
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        templates = []
        for row in rows:
            templates.append({
                "id": row[0],
                "template_id": row[1],
                "service_type": row[2],
                "category": row[3],
                "name": row[4],
                "description": row[5],
                "specifications": json.loads(row[6]),
                "created_at": row[7],
                "updated_at": row[8]
            })
        
        return templates
    
    # Deployment Management
    def save_deployment(self, deployment_data: dict) -> str:
        """Save deployment package"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        service_type = deployment_data.get('metadata', {}).get('service_type', 'unknown')
        deployment_id = self.generate_id("dep", {
            "service_type": service_type,
            "timestamp": datetime.now().isoformat()
        })
        
        cursor.execute('''
            INSERT INTO aws_deployments
            (deployment_id, service_type, specifications, task_description,
             policy_json, validator_script, test_cases, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            deployment_id,
            service_type,
            json.dumps(deployment_data.get('specifications', {})),
            deployment_data.get('task_description', ''),
            deployment_data.get('policy_json', ''),
            deployment_data.get('validator_script', ''),
            deployment_data.get('test_cases', ''),
            json.dumps(deployment_data.get('metadata', {}))
        ))
        
        # Log to history
        cursor.execute('''
            INSERT INTO deployment_history
            (deployment_id, action, details)
            VALUES (?, ?, ?)
        ''', (
            deployment_id,
            'created',
            json.dumps({"service_type": service_type})
        ))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Deployment saved: {deployment_id}")
        return deployment_id
    
    def get_deployment(self, deployment_id: str) -> Optional[Dict]:
        """Get deployment by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM aws_deployments WHERE deployment_id = ?
        ''', (deployment_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "deployment_id": row[1],
                "service_type": row[2],
                "specifications": json.loads(row[3]),
                "task_description": row[4],
                "policy_json": row[5],
                "validator_script": row[6],
                "test_cases": row[7],
                "metadata": json.loads(row[8]),
                "created_at": row[9],
                "status": row[10]
            }
        return None
    
    def list_deployments(self, limit: int = 50) -> List[Dict]:
        """List recent deployments"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT deployment_id, service_type, created_at, status
            FROM aws_deployments
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "deployment_id": row[0],
                "service_type": row[1],
                "created_at": row[2],
                "status": row[3]
            }
            for row in rows
        ]
    
    # Scenario Management
    def save_scenario(self, name: str, description: str, services: list,
                      requirements: dict) -> str:
        """Save multi-service scenario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        scenario_id = self.generate_id("scn", {
            "name": name,
            "services": services
        })
        
        try:
            cursor.execute('''
                INSERT INTO aws_scenarios
                (scenario_id, name, description, services, requirements)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                scenario_id,
                name,
                description,
                json.dumps(services),
                json.dumps(requirements)
            ))
            
            conn.commit()
            print(f"✅ Scenario saved: {scenario_id}")
            return scenario_id
            
        except sqlite3.IntegrityError:
            cursor.execute('''
                UPDATE aws_scenarios
                SET description = ?, services = ?, requirements = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE scenario_id = ?
            ''', (
                description,
                json.dumps(services),
                json.dumps(requirements),
                scenario_id
            ))
            conn.commit()
            print(f"✅ Scenario updated: {scenario_id}")
            return scenario_id
        
        finally:
            conn.close()
    
    def get_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Get scenario by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM aws_scenarios WHERE scenario_id = ? AND active = 1
        ''', (scenario_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "id": row[0],
                "scenario_id": row[1],
                "name": row[2],
                "description": row[3],
                "services": json.loads(row[4]),
                "requirements": json.loads(row[5]),
                "created_at": row[6],
                "updated_at": row[7],
                "active": row[8]
            }
        return None
    
    def list_scenarios(self) -> List[Dict]:
        """List all active scenarios"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT scenario_id, name, description, created_at
            FROM aws_scenarios
            WHERE active = 1
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "scenario_id": row[0],
                "name": row[1],
                "description": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]
    
    # Statistics
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count templates
        cursor.execute("SELECT COUNT(*) FROM aws_templates WHERE active = 1")
        template_count = cursor.fetchone()[0]
        
        # Count deployments
        cursor.execute("SELECT COUNT(*) FROM aws_deployments")
        deployment_count = cursor.fetchone()[0]
        
        # Count scenarios
        cursor.execute("SELECT COUNT(*) FROM aws_scenarios WHERE active = 1")
        scenario_count = cursor.fetchone()[0]
        
        # Get service type distribution
        cursor.execute('''
            SELECT service_type, COUNT(*) as count
            FROM aws_deployments
            GROUP BY service_type
            ORDER BY count DESC
            LIMIT 10
        ''')
        service_distribution = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "templates": template_count,
            "deployments": deployment_count,
            "scenarios": scenario_count,
            "service_distribution": service_distribution
        }


if __name__ == "__main__":
    # Test the database
    db = AWSAssessmentDatabase("test_aws.db")
    
    # Test template save
    template_id = db.save_template(
        service_type="vpc",
        category="networking",
        name="Standard VPC",
        description="Standard VPC configuration",
        specifications={
            "vpc_cidr": "10.0.0.0/16",
            "region": "us-east-2"
        }
    )
    
    print(f"\n✅ Template created: {template_id}")
    
    # Test template retrieval
    template = db.get_template(template_id)
    print(f"✅ Template retrieved: {template['name']}")
    
    # Test statistics
    stats = db.get_statistics()
    print(f"\n📊 Database Statistics:")
    print(f"   Templates: {stats['templates']}")
    print(f"   Deployments: {stats['deployments']}")
    print(f"   Scenarios: {stats['scenarios']}")