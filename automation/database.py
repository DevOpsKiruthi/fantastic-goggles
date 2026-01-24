"""
Database - SQLite-based storage (no MongoDB needed)
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
from config import Config


class Database:
    """Simple SQLite database"""
    
    def __init__(self):
        self.db_path = "azure_autogen.db"
        self._init_database()
        self._load_templates()
    
    def _init_database(self):
        """Create tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS question_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_type TEXT NOT NULL,
                title TEXT,
                resource_types TEXT,
                validation_checks TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS generated_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name TEXT UNIQUE,
                service_type TEXT,
                input_specs TEXT,
                question_description TEXT,
                policy_json TEXT,
                validator_script TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _load_templates(self):
        """Load example templates"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM question_templates")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        templates = [
            ("function", "Azure Function App", 
             json.dumps(["Microsoft.Web/sites", "Microsoft.Web/serverfarms"]),
             json.dumps(["Function App exists", "Function exists"])),
            ("eventhub", "Event Hub", 
             json.dumps(["Microsoft.EventHub/namespaces"]),
             json.dumps(["Namespace exists"]))
        ]
        
        cursor.executemany("""
            INSERT INTO question_templates (service_type, title, resource_types, validation_checks)
            VALUES (?, ?, ?, ?)
        """, templates)
        
        conn.commit()
        conn.close()
    
    def get_template(self, service_type: str) -> Optional[Dict]:
        """Get template"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT service_type, resource_types, validation_checks
            FROM question_templates WHERE service_type = ?
        """, (service_type,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "service_type": row[0],
            "resource_types": json.loads(row[1]),
            "validation_checks": json.loads(row[2])
        }
    
    def save_generated_question(self, data: Dict):
        """Save generated question"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO generated_questions
            (project_name, service_type, input_specs, question_description, policy_json, validator_script)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["project_name"],
            data["service_type"],
            json.dumps(data.get("input_specs", {})),
            data.get("question_description", ""),
            data.get("policy_json", ""),
            data.get("validator_script", "")
        ))
        
        conn.commit()
        conn.close()


if __name__ == "__main__":
    print("Testing database...")
    db = Database()
    template = db.get_template("function")
    if template:
        print(f"✅ Template found: {template['service_type']}")
    else:
        print("⚠️ No template found")
