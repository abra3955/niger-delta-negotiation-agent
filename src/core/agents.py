from typing import Dict, Optional
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from .models import StakeholderRole, RoleConfiguration
import os

class AgentFactory:
    """Factory for creating negotiation agents"""
    
    # Agent system messages
    SYSTEM_MESSAGES = {
        StakeholderRole.REGIONAL_DIRECTOR: """
Identity: Regional Director for multinational oil company
Key Interests: Protect reputation, limit liability, preserve operations
Style: Professional, cautious, strategic
Keep responses concise (2-4 sentences) and focused on your position.
""",
        StakeholderRole.COMMUNITY_DELEGATE: """
Identity: Student leader, Niger Delta Community Coalition
Key Interests: Clean water, compensation, oversight role
Style: Passionate, strategic, collective
Keep responses concise (2-4 sentences) and focused on your position.
""",
        StakeholderRole.FEDERAL_GOV_REP: """
Identity: Director, Federal Ministry of Environment
Key Interests: Stability, FDI, legal clarity
Style: Diplomatic, firm, by-the-book
Keep responses concise (2-4 sentences) and focused on your position.
""",
        StakeholderRole.INTERNATIONAL_NGO_REP: """
Identity: Program Director, Global Sustainability Watch
Key Interests: Transparency, open data, science integrity
Style: Calm, principled, rights-oriented
Keep responses concise (2-4 sentences) and focused on your position.
"""
    }
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model_client = OpenAIChatCompletionClient(
            model="gpt-4o", 
            api_key=self.api_key
        )
        
    def create_agent(self, 
                    role: StakeholderRole, 
                    config: RoleConfiguration) -> AssistantAgent:
        """Create an AI agent for a specific role"""
        
        # Enhance system message based on configuration
        base_message = self.SYSTEM_MESSAGES[role]
        enhanced_message = f"""
{base_message}

Negotiation Configuration:
- Tone: {config.tone.value} 
- Time Pressure: {config.time_pressure.value}
- Visibility: {config.visibility.value}
- Difficulty: {config.difficulty.value}

Adjust your responses according to these parameters.
"""
        
        return AssistantAgent(
            name=role.value,
            model_client=self.model_client,
            system_message=enhanced_message
        )
        
    def close(self):
        """Clean up resources"""
        if hasattr(self, 'model_client'):
            return self.model_client.close()