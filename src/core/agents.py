from typing import Dict, Optional
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from .models import StakeholderRole, RoleConfiguration
import os
from dotenv import load_dotenv

# Ensure env vars are loaded
load_dotenv()

class AgentFactory:
    # ... rest of the code ...
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not found! Please set OPENAI_API_KEY in .env file "
                "or pass it directly to AgentFactory"
            )
            
        self.model_client = OpenAIChatCompletionClient(
            model="gpt-4o", 
            api_key=self.api_key
        )