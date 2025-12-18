import asyncio
from typing import Dict, List, Optional, Any
from autogen_agentchat.messages import TextMessage
from autogen_agentchat.base import Response
from .models import (
    StakeholderRole, RoleConfiguration, 
    Message, ConversationState
)
from .agents import AgentFactory
from ..ui.console import NegotiationConsole

class SimulationController:
    """Main controller for the negotiation simulation"""
    
    def __init__(self):
        self.console = NegotiationConsole()
        self.agent_factory = AgentFactory()
        self.state = ConversationState()
        self.agents: Dict[StakeholderRole, Any] = {}
        self.user_role: Optional[StakeholderRole] = None
        # Track AutoGen message history
        self.autogen_messages = []
        
    async def initialize(self):
        """Initialize the simulation"""
        # Welcome and role selection
        self.console.display_welcome()
        self.user_role = self.console.select_role()
        
        # Configure user role
        user_config = self.console.configure_role()
        user_config.role = self.user_role
        
        # Set up state
        self.state.user_role = self.user_role
        self.state.ai_roles = [
            role for role in StakeholderRole 
            if role != self.user_role
        ]
        
        # Create AI agents
        self.console.console.print("\n[dim]Creating AI agents...[/dim]")
        for role in self.state.ai_roles:
            # Use default config for AI roles
            config = RoleConfiguration(role=role)
            self.agents[role] = self.agent_factory.create_agent(role, config)
            
        self.console.console.print("[green]✓ AI agents ready![/green]\n")
        
    async def run_turn(self, speaker: StakeholderRole) -> Message:
        """Execute a single turn"""
        if speaker == self.user_role:
            # User's turn
            content = self.console.get_user_input(speaker)
            message = Message(
                speaker=speaker,
                content=content,
                message_type="response" if self.state.turn_count > 0 else "statement"
            )
        else:
            # AI agent's turn
            agent = self.agents[speaker]
            
            try:
                # Prepare context from conversation history
                context_messages = []
                
                # Add conversation context
                if self.state.messages:
                    context = "Current negotiation discussion:\n"
                    for msg in self.state.messages[-5:]:  # Last 5 messages
                        context += f"{msg.speaker.value}: {msg.content}\n"
                    context += f"\nNow respond as {speaker.value}:"
                else:
                    context = f"Provide your opening statement as {speaker.value} for the Niger Delta negotiation."
                
                # Create a TextMessage for AutoGen
                incoming_message = TextMessage(content=context, source="system")
                
                # Generate response using on_messages method
                response = await agent.on_messages(
                    [incoming_message], 
                    cancellation_token=None
                )
                
                # Extract content from response
                if isinstance(response, Response):
                    content = response.chat_message.content
                elif hasattr(response, 'content'):
                    content = response.content
                else:
                    content = str(response)
                    
                message = Message(
                    speaker=speaker,
                    content=content,
                    message_type="response" if self.state.turn_count > 0 else "statement"
                )
                
            except Exception as e:
                # Fallback: Use the model client directly
                try:
                    system_message = self.agent_factory.SYSTEM_MESSAGES.get(
                        speaker, 
                        f"You are {speaker.value}"
                    )
                    
                    if self.state.messages:
                        context = "Current negotiation:\n"
                        for msg in self.state.messages[-5:]:
                            context += f"{msg.speaker.value}: {msg.content}\n"
                        user_message = f"{context}\nRespond as {speaker.value}:"
                    else:
                        user_message = "Provide your opening statement for the Niger Delta negotiation."
                    
                    # Use the model client directly
                    result = await self.agent_factory.model_client.create(
                        messages=[
                            {"role": "system", "content": system_message},
                            {"role": "user", "content": user_message}
                        ]
                    )
                    
                    content = result.content
                    
                    message = Message(
                        speaker=speaker,
                        content=content,
                        message_type="response" if self.state.turn_count > 0 else "statement"
                    )
                    
                except Exception as e2:
                    self.console.console.print(f"[red]Error: {str(e2)}[/red]")
                    message = Message(
                        speaker=speaker,
                        content=f"[Error: Unable to generate response]",
                        message_type="response"
                    )
            
        return message
        
    async def run(self):
        """Main simulation loop"""
        await self.initialize()
        
        # Initial positions phase
        self.console.display_phase_transition("Initial Positions")
        
        # Simple round-robin for initial statements
        all_roles = [self.state.user_role] + self.state.ai_roles
        
        try:
            for i in range(12):  # Limit turns for Phase 1
                speaker = all_roles[i % len(all_roles)]
                
                self.console.console.print(
                    f"[dim]Turn {i+1}: {speaker.value}'s turn[/dim]"
                )
                
                message = await self.run_turn(speaker)
                self.state.messages.append(message)
                self.console.display_message(message)
                self.state.turn_count += 1
                
                # Brief pause for readability
                if speaker != self.user_role:
                    await asyncio.sleep(1)
                    
        except KeyboardInterrupt:
            self.console.console.print("\n[yellow]Simulation paused[/yellow]")
        finally:
            await self.cleanup()
            
    async def cleanup(self):
        """Clean up resources"""
        self.console.console.print("\n[dim]Cleaning up...[/dim]")
        await self.agent_factory.close()