"""
Question Generator - Generates complete question descriptions from minimal specs
"""

import asyncio
from typing import Dict
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from config import Config
from database import Database


class QuestionGenerator:
    """Generates rich question descriptions from minimal specifications"""
    
    def __init__(self):
        self.model_client = Config.get_model_client()
        self.db = Database()
    
    def _create_agent(self):
        """Create AI agent for question generation"""
        return AssistantAgent(
            name="question_generator",
            model_client=self.model_client,
            system_message="""You are an Azure training content creator.

Create engaging, professional question descriptions for Azure cloud training.

STRUCTURE:
1. **Title**: Engaging and descriptive
2. **Scenario**: Real-world context (2-3 sentences)
3. **Task Details**: Bullet points of what to do
4. **Specifications**: Complete technical requirements
5. **Notes** (if applicable): Code templates, hints

STYLE:
- Professional and clear
- Real-world scenarios
- Specific technical details
- Encouraging tone

OUTPUT: Complete markdown-formatted question description."""
        )
    
    async def generate(self, specifications: Dict, service_type: str) -> str:
        """
        Generate complete question description
        
        Args:
            specifications: Input specs from user
            service_type: Detected service type
            
        Returns:
            Complete question description text
        """
        
        print("📝 Generating question description...")
        
        # Get example template for learning
        template = self.db.get_template(service_type)
        
        agent = self._create_agent()
        
        prompt = f"""
Create a complete Azure training question based on these specifications:

**Specifications:**
{self._format_specs(specifications)}

**Service Type:** {service_type}

**Learn from this structure:**
{template['description'] if template else 'No example available'}

Generate a similar professional question with all details.
"""
        
        messages = [TextMessage(content=prompt, source="user")]
        response = await agent.on_messages(messages, cancellation_token=None)
        
        question_text = response.chat_message.content
        
        print("✅ Question description generated")
        
        return question_text
    
    def _format_specs(self, specs: Dict) -> str:
        """Format specifications for display"""
        lines = []
        for key, value in specs.items():
            lines.append(f"* {key.replace('_', ' ').title()}: {value}")
        return "\n".join(lines)


async def test():
    """Test question generator"""
    generator = QuestionGenerator()
    
    specs = {
        "function_app_name": "<RG>-inventory",
        "location": "East US",
        "runtime": ".NET 8",
        "function_name": "CheckStock",
        "test_value": "LAPTOP2024"
    }
    
    question = await generator.generate(specs, "function")
    print("\n" + "="*80)
    print("Generated Question:")
    print("="*80)
    print(question)


if __name__ == "__main__":
    asyncio.run(test())
