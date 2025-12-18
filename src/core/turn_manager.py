from typing import List, Optional, Dict
from .models import (
    StakeholderRole, ConversationState, NegotiationPhase, Message
)

class TurnManager:
    """Manages the flow of the negotiation, including phases and turn ordering."""
    
    def __init__(self, user_role: StakeholderRole, ai_roles: List[StakeholderRole]):
        self.user_role = user_role
        self.ai_roles = ai_roles
        self.all_roles = [user_role] + ai_roles
        
        # Phase configuration
        self.phase_limits = {
            NegotiationPhase.INITIAL_POSITIONS: len(self.all_roles),  # One turn each
            NegotiationPhase.OPEN_DEBATE: 10,
            NegotiationPhase.PROPOSAL: 8,
            NegotiationPhase.AGREEMENT: 5
        }
        
        # Track turns per phase
        self.turns_in_current_phase = 0
        
    def get_next_speaker(self, state: ConversationState) -> StakeholderRole:
        """Determine who should speak next based on the current state."""
        
        if state.phase == NegotiationPhase.INITIAL_POSITIONS:
            # Strict round-robin for initial positions
            # Order: User -> AI 1 -> AI 2 -> ...
            current_index = state.turn_count % len(self.all_roles)
            return self.all_roles[current_index]
            
        elif state.phase == NegotiationPhase.OPEN_DEBATE:
            # Round-robin for now, but could be dynamic based on mentions
            # Ensure everyone gets a chance, but allow for back-and-forth
            last_speaker = state.current_speaker
            
            if last_speaker is None:
                return self.user_role
                
            # Simple round robin for now to ensure fairness
            try:
                last_index = self.all_roles.index(last_speaker)
                next_index = (last_index + 1) % len(self.all_roles)
                return self.all_roles[next_index]
            except ValueError:
                return self.user_role

        elif state.phase == NegotiationPhase.PROPOSAL:
             # Similar to debate but maybe prioritize those who haven't proposed?
             # For now, stick to round robin
            last_speaker = state.current_speaker
            if last_speaker is None:
                return self.user_role
            try:
                last_index = self.all_roles.index(last_speaker)
                next_index = (last_index + 1) % len(self.all_roles)
                return self.all_roles[next_index]
            except ValueError:
                return self.user_role
                
        else: # AGREEMENT
            # Round robin to close
            last_speaker = state.current_speaker
            if last_speaker is None:
                return self.user_role
            try:
                last_index = self.all_roles.index(last_speaker)
                next_index = (last_index + 1) % len(self.all_roles)
                return self.all_roles[next_index]
            except ValueError:
                return self.user_role

    def should_end_phase(self, state: ConversationState) -> bool:
        """Check if the current phase should end."""
        limit = self.phase_limits.get(state.phase, 10)
        return self.turns_in_current_phase >= limit

    def transition_phase(self, state: ConversationState) -> Optional[NegotiationPhase]:
        """Return the next phase if transition is needed, else None."""
        if not self.should_end_phase(state):
            return None
            
        # Define phase progression
        phases = [
            NegotiationPhase.INITIAL_POSITIONS,
            NegotiationPhase.OPEN_DEBATE,
            NegotiationPhase.PROPOSAL,
            NegotiationPhase.AGREEMENT
        ]
        
        try:
            current_index = phases.index(state.phase)
            if current_index + 1 < len(phases):
                next_phase = phases[current_index + 1]
                self.turns_in_current_phase = 0 # Reset counter for new phase
                return next_phase
            else:
                return None # End of simulation
        except ValueError:
            return None

    def record_turn(self):
        """Update internal counters after a turn is completed."""
        self.turns_in_current_phase += 1
