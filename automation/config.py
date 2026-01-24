"""
Configuration
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """System configuration"""
    
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
    
    OUTPUT_DIR = "generated_outputs"
    QUESTIONS_DIR = f"{OUTPUT_DIR}/questions"
    POLICIES_DIR = f"{OUTPUT_DIR}/policies"
    VALIDATORS_DIR = f"{OUTPUT_DIR}/validators"
    
    @classmethod
    def validate(cls):
        if not cls.AZURE_OPENAI_ENDPOINT or not cls.AZURE_OPENAI_API_KEY:
            raise ValueError("Missing Azure OpenAI credentials in .env")
    
    @classmethod
    def create_directories(cls):
        os.makedirs(cls.QUESTIONS_DIR, exist_ok=True)
        os.makedirs(cls.POLICIES_DIR, exist_ok=True)
        os.makedirs(cls.VALIDATORS_DIR, exist_ok=True)
    
    @classmethod
    def get_model_client(cls):
        cls.validate()
        
        try:
            from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
            
            return AzureOpenAIChatCompletionClient(
                model=cls.AZURE_OPENAI_DEPLOYMENT,  # FIXED: Added model parameter
                api_version=cls.AZURE_OPENAI_API_VERSION,
                azure_endpoint=cls.AZURE_OPENAI_ENDPOINT,
                api_key=cls.AZURE_OPENAI_API_KEY,
                model_info={
                    "vision": True,
                    "function_calling": True,
                    "json_output": True,
                    "structured_output": True,
                    "family": "gpt-4o",
                }
            )
        except ImportError:
            print("⚠️ autogen_ext not installed properly")
            print("Run: pip install 'autogen-ext[openai]'")
            raise


Config.create_directories()


if __name__ == "__main__":
    print("Testing configuration...")
    try:
        Config.validate()
        print("✅ Configuration valid!")
        client = Config.get_model_client()
        print("✅ Model client created!")
    except Exception as e:
        print(f"❌ {e}")
