from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from typing import Optional, List
from ..core.models import StakeholderRole, RoleConfiguration, Message

class NegotiationConsole:
    """Rich console UI for negotiation simulation"""
    
    def __init__(self):
        self.console = Console()
        
    def display_welcome(self):
        """Display welcome message"""
        welcome_text = """
[bold cyan]Niger Delta Multi-Stakeholder Negotiation Simulation[/bold cyan]

Welcome! You'll participate in a negotiation simulation addressing environmental, 
social, and economic challenges in the Niger Delta region.

You'll play one stakeholder role while AI controls the other three.
"""
        self.console.print(Panel(welcome_text, title="Welcome", border_style="cyan"))
        
    def select_role(self) -> StakeholderRole:
        """Interactive role selection"""
        self.console.print("\n[bold]Select your role:[/bold]\n")
        
        roles_table = Table(show_header=True, header_style="bold magenta")
        roles_table.add_column("Number", style="cyan", width=6)
        roles_table.add_column("Role", style="green")
        roles_table.add_column("Description")
        
        roles = list(StakeholderRole)
        descriptions = [
            "Multinational oil company representative",
            "Local community coalition leader", 
            "Federal government environmental director",
            "International NGO program director"
        ]
        
        for i, (role, desc) in enumerate(zip(roles, descriptions), 1):
            roles_table.add_row(str(i), role.value, desc)
            
        self.console.print(roles_table)
        
        while True:
            choice = Prompt.ask(
                "\nEnter number (1-4)", 
                choices=["1", "2", "3", "4"]
            )
            return roles[int(choice) - 1]
            
    def configure_role(self) -> RoleConfiguration:
        """Interactive role configuration"""
        self.console.print("\n[bold]Configure your negotiation parameters:[/bold]\n")
        
        # Tone selection
        tone = Prompt.ask(
            "Negotiation tone",
            choices=["Cooperative", "Neutral", "Contentious"],
            default="Neutral"
        )
        
        # Time pressure
        time = Prompt.ask(
            "Time pressure",
            choices=["1 Month", "6 Months", "No Deadline"],
            default="6 Months"
        )
        
        # Visibility
        visibility = Prompt.ask(
            "Negotiation visibility",
            choices=["Closed-Door", "Local Press", "Global Livestream"],
            default="Local Press"
        )
        
        # Difficulty
        difficulty = Prompt.ask(
            "Difficulty level",
            choices=["Easy", "Moderate", "Hard"],
            default="Moderate"
        )
        
        return RoleConfiguration(
            role=StakeholderRole.REGIONAL_DIRECTOR,  # Will be set later
            tone=tone,
            time_pressure=time,
            visibility=visibility,
            difficulty=difficulty
        )
        
    def display_message(self, message: Message):
        """Display a single message with formatting"""
        
        # Color coding by role
        colors = {
            StakeholderRole.REGIONAL_DIRECTOR: "yellow",
            StakeholderRole.COMMUNITY_DELEGATE: "green",
            StakeholderRole.FEDERAL_GOV_REP: "blue",
            StakeholderRole.INTERNATIONAL_NGO_REP: "magenta"
        }
        
        color = colors.get(message.speaker, "white")
        
        if message.message_type == "system":
            self.console.print(
                Panel(
                    message.content,
                    title="System",
                    border_style="dim"
                )
            )
        else:
            self.console.print(
                f"[bold {color}]{message.speaker.value}:[/bold {color}] {message.content}\n"
            )
            
    def get_user_input(self, role: StakeholderRole) -> str:
        """Get user input for their turn"""
        prompt = f"[bold cyan]{role.value}[/bold cyan] (You): "
        return Prompt.ask(prompt)
        
    def display_phase_transition(self, phase: str):
        """Display phase transition"""
        self.console.print(
            Panel(
                f"Moving to: [bold]{phase}[/bold]",
                title="Phase Transition",
                border_style="cyan"
            )
        )