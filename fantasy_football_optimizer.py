"""
Fantasy Football Trade Optimizer
=================================

A comprehensive tool to analyze fantasy football rosters and find beneficial trades.

Features:
- League and roster management
- Trade generation (1-for-1, 2-for-1, 2-for-2)
- Trade evaluation with scoring system
- AI integration placeholder
- Top trade recommendations

Author: Fantasy Football Trade Optimizer
Version: 1.0
"""

# =============================================================================
# SECTION 1: DATA CLASSES AND STRUCTURES
# =============================================================================

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from enum import Enum
import random
from itertools import combinations


class Position(Enum):
    """Valid fantasy football positions."""
    QB = "QB"
    RB = "RB"
    WR = "WR"
    TE = "TE"
    K = "K"
    DEF = "DEF"


@dataclass
class Player:
    """
    Represents a fantasy football player.
    
    Attributes:
        name: Player's name (e.g., "Christian McCaffrey")
        position: Player's position (QB, RB, WR, TE, K, DEF)
        projected_points: Expected fantasy points for the season
        team_name: NFL team the player plays for (optional)
        age: Player's age (for risk assessment)
        injury_risk: Risk level 1-5 (1=healthy, 5=high risk)
        upside: Potential to outperform projection (1-10 scale)
    """
    name: str
    position: Position
    projected_points: float
    team_name: str = ""
    age: int = 0
    injury_risk: int = 1  # 1-5 scale
    upside: int = 5  # 1-10 scale
    
    def get_value(self) -> float:
        """
        Calculate player's trade value based on multiple factors.
        
        This combines projected points with risk and upside adjustments.
        Higher value = more desirable player for trades.
        """
        base_value = self.projected_points
        
        # Adjust for injury risk (higher risk = lower value)
        risk_multiplier = 1.0 - (self.injury_risk - 1) * 0.05
        
        # Adjust for upside (higher upside = higher value)
        upside_multiplier = 1.0 + (self.upside - 5) * 0.03
        
        # Adjust for age (prime years 24-28 are best)
        age_multiplier = 1.0
        if self.age > 0:
            if 24 <= self.age <= 28:
                age_multiplier = 1.05
            elif self.age > 32:
                age_multiplier = 0.90
            elif self.age < 22:
                age_multiplier = 0.95
        
        return base_value * risk_multiplier * upside_multiplier * age_multiplier
    
    def __str__(self) -> str:
        """String representation of player."""
        return f"{self.name} ({self.position.value}) - {self.projected_points:.1f} pts"


@dataclass
class Team:
    """
    Represents a fantasy football team.
    
    Attributes:
        name: Team owner's name or team name
        roster: List of players on the team
    """
    name: str
    roster: List[Player] = field(default_factory=list)
    
    def get_players_by_position(self, position: Position) -> List[Player]:
        """Get all players at a specific position."""
        return [p for p in self.roster if p.position == position]
    
    def get_total_projected_points(self) -> float:
        """Calculate total projected points for the entire roster."""
        return sum(p.projected_points for p in self.roster)
    
    def get_position_counts(self) -> Dict[Position, int]:
        """Count how many players at each position."""
        counts = {}
        for pos in Position:
            counts[pos] = len(self.get_players_by_position(pos))
        return counts
    
    def get_average_value_at_position(self, position: Position) -> float:
        """Get average player value at a specific position."""
        players = self.get_players_by_position(position)
        if not players:
            return 0.0
        return sum(p.get_value() for p in players) / len(players)
    
    def has_positional_excess(self, position: Position, threshold: int = 3) -> bool:
        """Check if team has too many players at a position."""
        return len(self.get_players_by_position(position)) >= threshold
    
    def has_positional_need(self, position: Position, threshold: int = 2) -> bool:
        """Check if team needs more players at a position."""
        return len(self.get_players_by_position(position)) <= threshold
    
    def add_player(self, player: Player):
        """Add a player to the roster."""
        self.roster.append(player)
    
    def remove_player(self, player: Player):
        """Remove a player from the roster."""
        if player in self.roster:
            self.roster.remove(player)


# =============================================================================
# SECTION 2: LEAGUE MANAGEMENT
# =============================================================================

class FantasyLeague:
    """
    Manages the entire fantasy football league.
    
    Stores all teams, provides methods to add teams/players,
    and facilitates trade analysis.
    """
    
    def __init__(self, league_size: int = 12):
        """
        Initialize the league.
        
        Args:
            league_size: Number of teams in the league (default 12)
        """
        self.league_size = league_size
        self.teams: Dict[str, Team] = {}
        self.my_team_name: Optional[str] = None
    
    def add_team(self, team_name: str) -> Team:
        """
        Add a new team to the league.
        
        Args:
            team_name: Name of the team to add
            
        Returns:
            The created Team object
        """
        if team_name in self.teams:
            print(f"Warning: Team '{team_name}' already exists.")
            return self.teams[team_name]
        
        team = Team(name=team_name)
        self.teams[team_name] = team
        print(f"Added team: {team_name}")
        return team
    
    def set_my_team(self, team_name: str):
        """
        Set which team is "my team" (the user's team).
        
        Args:
            team_name: Name of the user's team
        """
        if team_name not in self.teams:
            raise ValueError(f"Team '{team_name}' not found in league.")
        self.my_team_name = team_name
        print(f"Set your team as: {team_name}")
    
    def get_my_team(self) -> Optional[Team]:
        """Get the user's team."""
        if self.my_team_name:
            return self.teams.get(self.my_team_name)
        return None
    
    def get_other_teams(self) -> List[Team]:
        """Get all teams except the user's team."""
        if not self.my_team_name:
            return list(self.teams.values())
        return [t for name, t in self.teams.items() if name != self.my_team_name]
    
    def add_player_to_team(self, team_name: str, player: Player):
        """
        Add a player to a specific team.
        
        Args:
            team_name: Name of the team
            player: Player object to add
        """
        if team_name not in self.teams:
            raise ValueError(f"Team '{team_name}' not found.")
        self.teams[team_name].add_player(player)
        print(f"Added {player.name} to {team_name}")
    
    def display_league_summary(self):
        """Print a summary of all teams and their rosters."""
        print("\n" + "="*60)
        print("LEAGUE SUMMARY")
        print("="*60)
        
        for team_name, team in self.teams.items():
            marker = " (YOUR TEAM)" if team_name == self.my_team_name else ""
            print(f"\n{team_name}{marker}")
            print(f"Total Projected Points: {team.get_total_projected_points():.1f}")
            print(f"Roster Size: {len(team.roster)}")
            
            # Show position breakdown
            pos_counts = team.get_position_counts()
            pos_str = ", ".join([f"{pos.value}: {count}" for pos, count in pos_counts.items() if count > 0])
            print(f"Positions: {pos_str}")
            
            # Show top 5 players by value
            sorted_roster = sorted(team.roster, key=lambda p: p.get_value(), reverse=True)
            print("Top Players:")
            for player in sorted_roster[:5]:
                print(f"  - {player.name} ({player.position.value}): {player.projected_points:.1f} pts")
        
        print("\n" + "="*60)


# =============================================================================
# SECTION 3: TRADE GENERATION
# =============================================================================

@dataclass
class TradeProposal:
    """
    Represents a potential trade between two teams.
    
    Attributes:
        my_team_gains: Players my team would receive
        my_team_gives: Players my team would give away
        other_team_name: Name of the opposing team
        other_team_gains: Players the other team would receive
        other_team_gives: Players the other team would give away
        trade_type: Type of trade (1-for-1, 2-for-1, 2-for-2)
    """
    my_team_gains: List[Player]
    my_team_gives: List[Player]
    other_team_name: str
    other_team_gains: List[Player]
    other_team_gives: List[Player]
    trade_type: str
    
    def get_my_team_point_change(self) -> float:
        """Calculate net point change for my team."""
        gains = sum(p.projected_points for p in self.my_team_gains)
        losses = sum(p.projected_points for p in self.my_team_gives)
        return gains - losses
    
    def get_other_team_point_change(self) -> float:
        """Calculate net point change for the other team."""
        gains = sum(p.projected_points for p in self.other_team_gains)
        losses = sum(p.projected_points for p in self.other_team_gives)
        return gains - losses
    
    def get_my_team_value_change(self) -> float:
        """Calculate net value change for my team."""
        gains = sum(p.get_value() for p in self.my_team_gains)
        losses = sum(p.get_value() for p in self.my_team_gives)
        return gains - losses
    
    def __str__(self) -> str:
        """String representation of the trade."""
        result = f"\nTrade Type: {self.trade_type}\n"
        result += f"Opponent: {self.other_team_name}\n\n"
        
        result += "My Team Receives:\n"
        for player in self.my_team_gains:
            result += f"  - {player.name} ({player.position.value})\n"
        
        result += "\nMy Team Gives:\n"
        for player in self.my_team_gives:
            result += f"  - {player.name} ({player.position.value})\n"
        
        result += f"\n{self.other_team_name} Receives:\n"
        for player in self.other_team_gains:
            result += f"  - {player.name} ({player.position.value})\n"
        
        result += f"\n{self.other_team_name} Gives:\n"
        for player in self.other_team_gives:
            result += f"  - {player.name} ({player.position.value})\n"
        
        return result


class TradeGenerator:
    """
    Generates realistic trade proposals between teams.
    
    Creates trades that make positional and value sense,
    avoiding unrealistic scenarios.
    """
    
    def __init__(self, league: FantasyLeague):
        """
        Initialize the trade generator.
        
        Args:
            league: The FantasyLeague object to analyze
        """
        self.league = league
        self.max_value_difference = 30.0  # Maximum allowed value gap in a trade
        self.min_value_threshold = 5.0  # Minimum player value to consider
    
    def _is_positional_trade_sensible(
        self, 
        my_team: Team, 
        other_team: Team,
        my_gains: List[Player],
        my_gives: List[Player]
    ) -> bool:
        """
        Check if a trade makes positional sense for both teams.
        
        A trade is sensible if:
        - My team doesn't end up with too many/few players at a position
        - Other team doesn't end up with too many/few players at a position
        - At least one team addresses a positional need
        """
        # Simulate the trade
        my_new_roster = [p for p in my_team.roster if p not in my_gives] + my_gains
        other_new_roster = [p for p in other_team.roster if p not in my_gains] + my_gives
        
        # Count positions after trade
        my_pos_counts = {}
        other_pos_counts = {}
        for pos in Position:
            my_pos_counts[pos] = len([p for p in my_new_roster if p.position == pos])
            other_pos_counts[pos] = len([p for p in other_new_roster if p.position == pos])
        
        # Check for impossible roster situations (0 players at a started position)
        started_positions = [Position.QB, Position.RB, Position.WR, Position.TE]
        for pos in started_positions:
            if my_pos_counts[pos] == 0 or other_pos_counts[pos] == 0:
                return False
        
        # Check that we're not creating extreme imbalances
        for pos in Position:
            if my_pos_counts[pos] > 6 or other_pos_counts[pos] > 6:
                return False
        
        return True
    
    def _is_value_trade_fair(
        self, 
        my_gains: List[Player],
        my_gives: List[Player],
        tolerance: float = 0.4
    ) -> bool:
        """
        Check if a trade is fair in terms of player values.
        
        Args:
            my_gains: Players my team receives
            my_gives: Players my team gives
            tolerance: Allowed value imbalance (0.4 = 40% difference max)
            
        Returns:
            True if trade is reasonably fair
        """
        my_gains_value = sum(p.get_value() for p in my_gains)
        my_gives_value = sum(p.get_value() for p in my_gives)
        
        if my_gives_value == 0:
            return my_gains_value < self.max_value_difference
        
        ratio = my_gains_value / my_gives_value
        
        # Allow some imbalance but not extreme cases
        return (1 - tolerance) <= ratio <= (1 + tolerance)
    
    def _avoid_superstar_for_backup(
        self,
        my_gains: List[Player],
        my_gives: List[Player],
        other_team: Team
    ) -> bool:
        """
        Prevent trading backup players for superstars.
        
        Returns True if trade should be rejected (superstar for backup scenario).
        """
        my_max_value = max((p.get_value() for p in my_gives), default=0)
        other_max_value = max((p.get_value() for p in my_gains), default=0)
        
        # If other team is giving a superstar (>20 pts) for our backup (<8 pts)
        if other_max_value > 20 and my_max_value < 8:
            return True
        
        # Check the reverse too
        other_min_value = min((p.get_value() for p in my_gains), default=float('inf'))
        my_min_value = min((p.get_value() for p in my_gives), default=float('inf'))
        
        if my_min_value > 20 and other_min_value < 8:
            return True
        
        return False
    
    def generate_1for1_trades(self) -> List[TradeProposal]:
        """
        Generate all valid 1-for-1 trade possibilities.
        
        Returns:
            List of TradeProposal objects
        """
        trades = []
        my_team = self.league.get_my_team()
        
        if not my_team:
            return trades
        
        for other_team in self.league.get_other_teams():
            # Try each player from my team vs each player from other team
            for my_player in my_team.roster:
                if my_player.get_value() < self.min_value_threshold:
                    continue
                    
                for other_player in other_team.roster:
                    if other_player.get_value() < self.min_value_threshold:
                        continue
                    
                    # Skip same player
                    if my_player.name == other_player.name:
                        continue
                    
                    my_gains = [other_player]
                    my_gives = [my_player]
                    
                    # Check if trade is sensible
                    if not self._is_positional_trade_sensible(my_team, other_team, my_gains, my_gives):
                        continue
                    
                    if not self._is_value_trade_fair(my_gains, my_gives):
                        continue
                    
                    if self._avoid_superstar_for_backup(my_gains, my_gives, other_team):
                        continue
                    
                    trade = TradeProposal(
                        my_team_gains=my_gains,
                        my_team_gives=my_gives,
                        other_team_name=other_team.name,
                        other_team_gains=my_gives,
                        other_team_gives=my_gains,
                        trade_type="1-for-1"
                    )
                    trades.append(trade)
        
        return trades
    
    def generate_2for1_trades(self) -> List[TradeProposal]:
        """
        Generate all valid 2-for-1 trade possibilities.
        
        My team gives 2 players, receives 1 player (or vice versa).
        
        Returns:
            List of TradeProposal objects
        """
        trades = []
        my_team = self.league.get_my_team()
        
        if not my_team or len(my_team.roster) < 2:
            return trades
        
        for other_team in self.league.get_other_teams():
            if len(other_team.roster) < 2:
                continue
            
            # Scenario 1: My team gives 2, gets 1
            for my_pair in combinations(my_team.roster, 2):
                my_pair_list = list(my_pair)
                
                if sum(p.get_value() for p in my_pair_list) < self.min_value_threshold * 2:
                    continue
                
                for other_player in other_team.roster:
                    if other_player.get_value() < self.min_value_threshold:
                        continue
                    
                    my_gains = [other_player]
                    my_gives = my_pair_list
                    
                    if not self._is_positional_trade_sensible(my_team, other_team, my_gains, my_gives):
                        continue
                    
                    if not self._is_value_trade_fair(my_gains, my_gives, tolerance=0.5):
                        continue
                    
                    if self._avoid_superstar_for_backup(my_gains, my_gives, other_team):
                        continue
                    
                    trade = TradeProposal(
                        my_team_gains=my_gains,
                        my_team_gives=my_gives,
                        other_team_name=other_team.name,
                        other_team_gains=my_gives,
                        other_team_gives=my_gains,
                        trade_type="2-for-1 (Give 2, Get 1)"
                    )
                    trades.append(trade)
            
            # Scenario 2: My team gives 1, gets 2
            for other_pair in combinations(other_team.roster, 2):
                other_pair_list = list(other_pair)
                
                if sum(p.get_value() for p in other_pair_list) < self.min_value_threshold * 2:
                    continue
                
                for my_player in my_team.roster:
                    if my_player.get_value() < self.min_value_threshold:
                        continue
                    
                    my_gains = other_pair_list
                    my_gives = [my_player]
                    
                    if not self._is_positional_trade_sensible(my_team, other_team, my_gains, my_gives):
                        continue
                    
                    if not self._is_value_trade_fair(my_gains, my_gives, tolerance=0.5):
                        continue
                    
                    if self._avoid_superstar_for_backup(my_gains, my_gives, other_team):
                        continue
                    
                    trade = TradeProposal(
                        my_team_gains=my_gains,
                        my_team_gives=my_gives,
                        other_team_name=other_team.name,
                        other_team_gains=my_gives,
                        other_team_gives=my_gains,
                        trade_type="2-for-1 (Give 1, Get 2)"
                    )
                    trades.append(trade)
        
        return trades
    
    def generate_2for2_trades(self) -> List[TradeProposal]:
        """
        Generate all valid 2-for-2 trade possibilities.
        
        Returns:
            List of TradeProposal objects
        """
        trades = []
        my_team = self.league.get_my_team()
        
        if not my_team or len(my_team.roster) < 2:
            return trades
        
        for other_team in self.league.get_other_teams():
            if len(other_team.roster) < 2:
                continue
            
            # Limit iterations for performance
            my_pairs = list(combinations(my_team.roster, 2))[:50]  # Limit to first 50
            other_pairs = list(combinations(other_team.roster, 2))[:50]
            
            for my_pair in my_pairs:
                my_pair_list = list(my_pair)
                
                if sum(p.get_value() for p in my_pair_list) < self.min_value_threshold * 2:
                    continue
                
                for other_pair in other_pairs:
                    other_pair_list = list(other_pair)
                    
                    if sum(p.get_value() for p in other_pair_list) < self.min_value_threshold * 2:
                        continue
                    
                    # Skip if any player is in both pairs
                    my_names = {p.name for p in my_pair_list}
                    other_names = {p.name for p in other_pair_list}
                    if my_names & other_names:
                        continue
                    
                    my_gains = other_pair_list
                    my_gives = my_pair_list
                    
                    if not self._is_positional_trade_sensible(my_team, other_team, my_gains, my_gives):
                        continue
                    
                    if not self._is_value_trade_fair(my_gains, my_gives):
                        continue
                    
                    if self._avoid_superstar_for_backup(my_gains, my_gives, other_team):
                        continue
                    
                    trade = TradeProposal(
                        my_team_gains=my_gains,
                        my_team_gives=my_gives,
                        other_team_name=other_team.name,
                        other_team_gains=my_gives,
                        other_team_gives=my_gains,
                        trade_type="2-for-2"
                    )
                    trades.append(trade)
        
        return trades
    
    def generate_all_trades(self) -> List[TradeProposal]:
        """
        Generate all possible trades (1-for-1, 2-for-1, 2-for-2).
        
        Returns:
            Combined list of all trade proposals
        """
        print("Generating 1-for-1 trades...")
        trades_1for1 = self.generate_1for1_trades()
        print(f"  Found {len(trades_1for1)} possible 1-for-1 trades")
        
        print("Generating 2-for-1 trades...")
        trades_2for1 = self.generate_2for1_trades()
        print(f"  Found {len(trades_2for1)} possible 2-for-1 trades")
        
        print("Generating 2-for-2 trades...")
        trades_2for2 = self.generate_2for2_trades()
        print(f"  Found {len(trades_2for2)} possible 2-for-2 trades")
        
        all_trades = trades_1for1 + trades_2for1 + trades_2for2
        print(f"\nTotal trades generated: {len(all_trades)}")
        
        return all_trades


# =============================================================================
# SECTION 4: TRADE EVALUATION AND SCORING
# =============================================================================

@dataclass
class TradeEvaluation:
    """
    Contains the evaluation score and analysis for a trade.
    
    Attributes:
        trade: The TradeProposal being evaluated
        overall_score: Score from 1-100
        point_improvement: How much my team's points improve
        positional_fit_score: How well the trade fits positional needs (0-100)
        value_score: Fairness of player values (0-100)
        depth_score: Impact on roster depth (0-100)
        upside_score: Potential upside gained (0-100)
        risk_score: Risk assessment (0-100, higher is safer)
        explanation: Human-readable explanation of the score
    """
    trade: TradeProposal
    overall_score: int
    point_improvement: float
    positional_fit_score: int
    value_score: int
    depth_score: int
    upside_score: int
    risk_score: int
    explanation: List[str]
    
    def __str__(self) -> str:
        """String representation of the evaluation."""
        result = f"\n{'='*60}\n"
        result += f"TRADE EVALUATION - Score: {self.overall_score}/100\n"
        result += f"{'='*60}\n\n"
        
        result += str(self.trade)
        
        result += f"\nPoint Change for My Team: {self.point_improvement:+.1f}\n"
        result += f"Positional Fit: {self.positional_fit_score}/100\n"
        result += f"Value Fairness: {self.value_score}/100\n"
        result += f"Depth Impact: {self.depth_score}/100\n"
        result += f"Upside Gained: {self.upside_score}/100\n"
        result += f"Risk Level: {self.risk_score}/100 (higher = safer)\n"
        
        result += "\nWhy This Trade:\n"
        for reason in self.explanation:
            result += f"  • {reason}\n"
        
        return result


class TradeEvaluator:
    """
    Evaluates and scores trade proposals.
    
    Uses multiple factors to determine trade quality:
    - Point improvement
    - Positional needs
    - Player depth
    - Value fairness
    - Upside potential
    - Risk assessment
    """
    
    def __init__(self, league: FantasyLeague):
        """
        Initialize the evaluator.
        
        Args:
            league: The FantasyLeague object
        """
        self.league = league
    
    def _calculate_positional_need_score(self, team: Team, position: Position) -> float:
        """
        Calculate how much a team needs a specific position.
        
        Returns:
            Score from 0-100 (higher = more need)
        """
        count = len(team.get_players_by_position(position))
        
        # Ideal roster composition (adjust based on league settings)
        ideal_counts = {
            Position.QB: 2,
            Position.RB: 5,
            Position.WR: 5,
            Position.TE: 3,
            Position.K: 1,
            Position.DEF: 1
        }
        
        ideal = ideal_counts.get(position, 3)
        
        if count < ideal:
            # Need more players at this position
            need = ideal - count
            return min(100, need * 30)
        elif count > ideal + 2:
            # Excess players - might want to trade away
            excess = count - ideal
            return max(0, 100 - excess * 20)
        else:
            # Adequate depth
            return 50
    
    def _evaluate_positional_fit(self, trade: TradeProposal) -> Tuple[int, List[str]]:
        """
        Evaluate how well the trade fits positional needs.
        
        Returns:
            Tuple of (score 0-100, list of explanations)
        """
        my_team = self.league.get_my_team()
        other_team = self.league.teams[trade.other_team_name]
        
        explanations = []
        score = 50  # Start neutral
        
        # Analyze what my team receives
        for player in trade.my_team_gains:
            need_score = self._calculate_positional_need_score(my_team, player.position)
            if need_score > 70:
                score += 15
                explanations.append(f"Addresses need at {player.position.value} (you only have {len(my_team.get_players_by_position(player.position))})")
            elif need_score > 50:
                score += 5
        
        # Analyze what my team gives away
        for player in trade.my_team_gives:
            need_score = self._calculate_positional_need_score(my_team, player.position)
            if need_score < 30:
                score += 10
                explanations.append(f"Trading from {player.position.value} depth (you have {len(my_team.get_players_by_position(player.position))})")
            elif need_score > 70:
                score -= 20
                explanations.append(f"WARNING: Trading away needed {player.position.value}")
        
        # Analyze other team's perspective (they need to accept the trade)
        for player in trade.other_team_gains:  # What other team receives
            need_score = self._calculate_positional_need_score(other_team, player.position)
            if need_score > 70:
                score += 10
                explanations.append(f"Opponent needs {player.position.value}, making trade more likely")
        
        # Cap the score
        score = max(0, min(100, score))
        
        return score, explanations
    
    def _evaluate_value_fairness(self, trade: TradeProposal) -> Tuple[int, List[str]]:
        """
        Evaluate the fairness of player values in the trade.
        
        Returns:
            Tuple of (score 0-100, list of explanations)
        """
        explanations = []
        
        my_gains_value = sum(p.get_value() for p in trade.my_team_gains)
        my_gives_value = sum(p.get_value() for p in trade.my_team_gives)
        
        if my_gives_value == 0:
            return 50, ["No value given"]
        
        ratio = my_gains_value / my_gives_value
        
        if 0.9 <= ratio <= 1.1:
            score = 95
            explanations.append("Excellent value balance - very fair trade")
        elif 0.8 <= ratio < 0.9:
            score = 80
            explanations.append("Slight value deficit, but reasonable")
        elif 1.1 < ratio <= 1.2:
            score = 85
            explanations.append("Getting slightly better value - good for you!")
        elif 0.7 <= ratio < 0.8:
            score = 60
            explanations.append("Giving up some value, may need other benefits")
        elif 1.2 < ratio <= 1.3:
            score = 75
            explanations.append("Getting good value, opponent may hesitate")
        else:
            score = 40
            explanations.append("Significant value imbalance")
        
        return score, explanations
    
    def _evaluate_depth_impact(self, trade: TradeProposal) -> Tuple[int, List[str]]:
        """
        Evaluate how the trade affects roster depth.
        
        Returns:
            Tuple of (score 0-100, list of explanations)
        """
        my_team = self.league.get_my_team()
        explanations = []
        score = 50
        
        # Simulate roster after trade
        new_roster = [p for p in my_team.roster if p not in trade.my_team_gives] + trade.my_team_gains
        
        # Count positions before and after
        before_counts = my_team.get_position_counts()
        after_counts = {}
        for pos in Position:
            after_counts[pos] = len([p for p in new_roster if p.position == pos])
        
        # Check if we're improving depth at scarce positions
        for pos in [Position.RB, Position.WR, Position.TE]:
            if after_counts[pos] > before_counts[pos]:
                score += 10
                explanations.append(f"Improves {pos.value} depth ({before_counts[pos]} → {after_counts[pos]})")
            elif after_counts[pos] < before_counts[pos] and before_counts[pos] <= 3:
                score -= 15
                explanations.append(f"Reduces thin {pos.value} depth")
        
        # Check for improving starting lineup quality
        avg_before = sum(p.get_value() for p in my_team.roster) / len(my_team.roster) if my_team.roster else 0
        avg_after = sum(p.get_value() for p in new_roster) / len(new_roster) if new_roster else 0
        
        if avg_after > avg_before * 1.05:
            score += 15
            explanations.append("Improves average roster quality")
        elif avg_after > avg_before:
            score += 5
        
        score = max(0, min(100, score))
        return score, explanations
    
    def _evaluate_upside(self, trade: TradeProposal) -> Tuple[int, List[str]]:
        """
        Evaluate the upside potential gained in the trade.
        
        Returns:
            Tuple of (score 0-100, list of explanations)
        """
        explanations = []
        
        my_gains_upside = sum(p.upside for p in trade.my_team_gains)
        my_gives_upside = sum(p.upside for p in trade.my_team_gives)
        
        avg_gains = my_gains_upside / len(trade.my_team_gains) if trade.my_team_gains else 0
        avg_gives = my_gives_upside / len(trade.my_team_gives) if trade.my_team_gives else 0
        
        if avg_gains >= 8:
            score = 90
            explanations.append("Acquiring high-upside player(s)")
        elif avg_gains >= 6:
            score = 70
            explanations.append("Good upside in acquired players")
        elif avg_gains >= avg_gives:
            score = 55
            explanations.append("Similar upside to what's given")
        else:
            score = 40
            explanations.append("Trading away upside")
        
        # Bonus for young players with upside
        for player in trade.my_team_gains:
            if player.age > 0 and player.age <= 25 and player.upside >= 7:
                score += 5
                explanations.append(f"{player.name} is young ({player.age}) with breakout potential")
        
        score = max(0, min(100, score))
        return score, explanations
    
    def _evaluate_risk(self, trade: TradeProposal) -> Tuple[int, List[str]]:
        """
        Evaluate the risk level of the trade.
        
        Returns:
            Tuple of (score 0-100, list of explanations)
            Higher score = safer trade
        """
        explanations = []
        
        my_gains_risk = sum(p.injury_risk for p in trade.my_team_gains)
        my_gives_risk = sum(p.injury_risk for p in trade.my_team_gives)
        
        avg_gains_risk = my_gains_risk / len(trade.my_team_gains) if trade.my_team_gains else 0
        avg_gives_risk = my_gives_risk / len(trade.my_team_gives) if trade.my_team_gives else 0
        
        # Lower injury risk is better (inverse scoring)
        if avg_gains_risk <= 2:
            score = 90
            explanations.append("Acquiring healthy, low-risk player(s)")
        elif avg_gains_risk <= 3:
            score = 70
            explanations.append("Moderate injury risk")
        elif avg_gains_risk <= 4:
            score = 50
            explanations.append("Elevated injury risk")
        else:
            score = 30
            explanations.append("High injury risk acquisition")
        
        # Compare to what we're giving
        if avg_gains_risk < avg_gives_risk:
            score += 10
            explanations.append("Reducing overall injury risk")
        elif avg_gains_risk > avg_gives_risk:
            score -= 10
            explanations.append("Taking on more injury risk")
        
        score = max(0, min(100, score))
        return score, explanations
    
    def evaluate_trade(self, trade: TradeProposal) -> TradeEvaluation:
        """
        Perform complete evaluation of a trade proposal.
        
        Args:
            trade: TradeProposal to evaluate
            
        Returns:
            TradeEvaluation with scores and explanations
        """
        all_explanations = []
        
        # Calculate point improvement
        point_improvement = trade.get_my_team_point_change()
        
        # Evaluate each component
        positional_score, positional_exp = self._evaluate_positional_fit(trade)
        all_explanations.extend(positional_exp)
        
        value_score, value_exp = self._evaluate_value_fairness(trade)
        all_explanations.extend(value_exp)
        
        depth_score, depth_exp = self._evaluate_depth_impact(trade)
        all_explanations.extend(depth_exp)
        
        upside_score, upside_exp = self._evaluate_upside(trade)
        all_explanations.extend(upside_exp)
        
        risk_score, risk_exp = self._evaluate_risk(trade)
        all_explanations.extend(risk_exp)
        
        # Add point improvement explanation
        if point_improvement > 3:
            all_explanations.append(f"Significant point improvement (+{point_improvement:.1f})")
        elif point_improvement > 0:
            all_explanations.append(f"Modest point improvement (+{point_improvement:.1f})")
        elif point_improvement < -3:
            all_explanations.append(f"Point decrease ({point_improvement:.1f}), but may help elsewhere")
        
        # Calculate weighted overall score
        # Weights can be adjusted based on user preferences
        weights = {
            'positional': 0.25,
            'value': 0.20,
            'depth': 0.20,
            'upside': 0.15,
            'risk': 0.10,
            'points': 0.10
        }
        
        # Normalize point improvement to 0-100 scale
        point_score = min(100, max(0, 50 + point_improvement * 5))
        
        overall_score = int(
            positional_score * weights['positional'] +
            value_score * weights['value'] +
            depth_score * weights['depth'] +
            upside_score * weights['upside'] +
            risk_score * weights['risk'] +
            point_score * weights['points']
        )
        
        # Ensure score is in valid range
        overall_score = max(1, min(100, overall_score))
        
        return TradeEvaluation(
            trade=trade,
            overall_score=overall_score,
            point_improvement=point_improvement,
            positional_fit_score=positional_score,
            value_score=value_score,
            depth_score=depth_score,
            upside_score=upside_score,
            risk_score=risk_score,
            explanation=all_explanations
        )
    
    def evaluate_all_trades(self, trades: List[TradeProposal]) -> List[TradeEvaluation]:
        """
        Evaluate multiple trades and sort by score.
        
        Args:
            trades: List of TradeProposal objects
            
        Returns:
            List of TradeEvaluation objects, sorted by score (highest first)
        """
        evaluations = []
        
        for trade in trades:
            evaluation = self.evaluate_trade(trade)
            evaluations.append(evaluation)
        
        # Sort by overall score (descending)
        evaluations.sort(key=lambda e: e.overall_score, reverse=True)
        
        return evaluations


# =============================================================================
# SECTION 5: AI INTEGRATION (PLACEHOLDER)
# =============================================================================

class AITradeAnalyzer:
    """
    AI-powered trade analysis.
    
    This is a placeholder for future AI integration.
    Currently uses rule-based analysis, but structured for easy
    connection to OpenAI API or other LLM services.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the AI analyzer.
        
        Args:
            api_key: API key for AI service (e.g., OpenAI)
        """
        self.api_key = api_key
        self.ai_enabled = api_key is not None
    
    def analyze_trade_with_ai(self, trade: TradeProposal, evaluation: TradeEvaluation) -> str:
        """
        Analyze a trade using AI.
        
        This function is structured to easily connect to OpenAI API later.
        Currently returns a placeholder response.
        
        Args:
            trade: The trade proposal to analyze
            evaluation: The trade evaluation
            
        Returns:
            AI-generated analysis text
        """
        if not self.ai_enabled:
            return self._generate_rule_based_analysis(trade, evaluation)
        
        # TODO: Implement OpenAI API call here
        # Example structure for future implementation:
        """
        import openai
        
        client = openai.OpenAI(api_key=self.api_key)
        
        prompt = self._create_ai_prompt(trade, evaluation)
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a fantasy football expert."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500
        )
        
        return response.choices[0].message.content
        """
        
        return self._generate_rule_based_analysis(trade, evaluation)
    
    def _create_ai_prompt(self, trade: TradeProposal, evaluation: TradeEvaluation) -> str:
        """
        Create a prompt for AI analysis.
        
        This will be used when connecting to OpenAI API.
        """
        prompt = f"""Analyze this fantasy football trade:

MY TEAM RECEIVES:
{', '.join([f'{p.name} ({p.position.value}, {p.projected_points} pts)' for p in trade.my_team_gains])}

MY TEAM GIVES:
{', '.join([f'{p.name} ({p.position.value}, {p.projected_points} pts)' for p in trade.my_team_gives])}

OPPONENT: {trade.other_team_name}

Trade Type: {trade.trade_type}
Point Change: {evaluation.point_improvement:+.1f}
Overall Score: {evaluation.overall_score}/100

Provide:
1. Should I make this trade? (Yes/No/Maybe)
2. Key reasons why or why not
3. Any concerns about the trade
4. Long-term impact assessment
"""
        return prompt
    
    def _generate_rule_based_analysis(self, trade: TradeProposal, evaluation: TradeEvaluation) -> str:
        """
        Generate analysis using rule-based logic (placeholder until AI is connected).
        
        Args:
            trade: The trade proposal
            evaluation: The trade evaluation
            
        Returns:
            Analysis text
        """
        analysis_parts = []
        
        # Overall recommendation
        if evaluation.overall_score >= 80:
            analysis_parts.append("STRONG RECOMMENDATION: This trade significantly benefits your team.")
        elif evaluation.overall_score >= 65:
            analysis_parts.append("RECOMMENDATION: This trade is favorable for your team.")
        elif evaluation.overall_score >= 50:
            analysis_parts.append("NEUTRAL: This trade is fairly even, consider other factors.")
        else:
            analysis_parts.append("NOT RECOMMENDED: This trade does not benefit your team.")
        
        # Key strengths
        if evaluation.positional_fit_score >= 80:
            analysis_parts.append("✓ Excellent positional fit - addresses team needs")
        
        if evaluation.value_score >= 80:
            analysis_parts.append("✓ Great value - you're getting fair or better deal")
        
        if evaluation.upside_score >= 75:
            analysis_parts.append("✓ High upside potential in acquired players")
        
        if evaluation.risk_score >= 75:
            analysis_parts.append("✓ Low risk - healthy players with proven production")
        
        # Concerns
        if evaluation.point_improvement < 0:
            analysis_parts.append(f"⚠ Note: Slight point decrease ({evaluation.point_improvement:.1f}), but may help in other areas")
        
        if evaluation.risk_score < 50:
            analysis_parts.append("⚠ Caution: Acquired players have elevated injury risk")
        
        if evaluation.value_score < 50:
            analysis_parts.append("⚠ Warning: Value imbalance - you may be giving up too much")
        
        return "\n".join(analysis_parts)
    
    def enable_ai(self, api_key: str):
        """
        Enable AI features with an API key.
        
        Args:
            api_key: API key for the AI service
        """
        self.api_key = api_key
        self.ai_enabled = True
        print("AI analysis enabled!")


# =============================================================================
# SECTION 6: MAIN OPTIMIZER CLASS
# =============================================================================

class TradeOptimizer:
    """
    Main class that orchestrates the trade optimization process.
    
    Brings together league management, trade generation,
    evaluation, and AI analysis.
    """
    
    def __init__(self, league_size: int = 12):
        """
        Initialize the trade optimizer.
        
        Args:
            league_size: Number of teams in the league
        """
        self.league = FantasyLeague(league_size=league_size)
        self.generator = TradeGenerator(self.league)
        self.evaluator = TradeEvaluator(self.league)
        self.ai_analyzer = AITradeAnalyzer()
        self.cached_evaluations: List[TradeEvaluation] = []
    
    def setup_sample_league(self):
        """
        Set up a sample league with example data for testing.
        
        This creates realistic fantasy football rosters to demonstrate
        the optimizer's capabilities.
        """
        print("Setting up sample league...")
        
        # Create teams
        team_names = [
            "Your Team",
            "Gridiron Giants",
            "End Zone Warriors",
            "Touchdown Titans",
            "Blitz Brigade",
            "Fantasy Kings",
            "Pigskin Prophets",
            "Hail Mary Heroes",
            "Red Zone Raiders",
            "Fourth Down Fighters",
            "Gridiron Gladiators",
            "Championship Chasers"
        ]
        
        for name in team_names:
            self.league.add_team(name)
        
        # Set your team
        self.league.set_my_team("Your Team")
        
        # Sample player database (name, position, projected_points, nfl_team, age, injury_risk, upside)
        players_data = [
            # Elite QBs
            ("Patrick Mahomes", Position.QB, 28.5, "KC", 28, 1, 8),
            ("Josh Allen", Position.QB, 27.8, "BUF", 27, 2, 8),
            ("Jalen Hurts", Position.QB, 26.2, "PHI", 25, 2, 8),
            ("Lamar Jackson", Position.QB, 25.5, "BAL", 27, 3, 9),
            ("Joe Burrow", Position.QB, 24.8, "CIN", 27, 3, 7),
            ("Justin Herbert", Position.QB, 23.5, "LAC", 25, 2, 8),
            ("Dak Prescott", Position.QB, 22.0, "DAL", 30, 2, 6),
            ("Tua Tagovailoa", Position.QB, 21.5, "MIA", 25, 4, 7),
            ("C.J. Stroud", Position.QB, 21.0, "HOU", 22, 1, 9),
            ("Jordan Love", Position.QB, 20.5, "GB", 25, 2, 8),
            ("Anthony Richardson", Position.QB, 19.0, "IND", 22, 4, 10),
            ("Brock Purdy", Position.QB, 22.5, "SF", 24, 2, 7),
            
            # Elite RBs
            ("Christian McCaffrey", Position.RB, 24.5, "SF", 27, 3, 7),
            ("Tyreek Hill", Position.WR, 23.8, "MIA", 29, 1, 7),
            ("CeeDee Lamb", Position.WR, 22.5, "DAL", 24, 1, 9),
            ("Ja'Marr Chase", Position.WR, 22.0, "CIN", 23, 2, 9),
            ("Amon-Ra St. Brown", Position.WR, 21.5, "DET", 24, 1, 8),
            ("A.J. Brown", Position.WR, 21.0, "PHI", 26, 2, 7),
            ("Stefon Diggs", Position.WR, 20.5, "BUF", 30, 1, 6),
            ("Davante Adams", Position.WR, 20.0, "LV", 31, 2, 6),
            ("Garrett Wilson", Position.WR, 19.5, "NYJ", 23, 2, 9),
            ("Chris Olave", Position.WR, 19.0, "NO", 23, 2, 8),
            ("DeVonta Smith", Position.WR, 18.5, "PHI", 25, 2, 7),
            ("Drake London", Position.WR, 17.5, "ATL", 22, 2, 8),
            
            # RBs
            ("Bijan Robinson", Position.RB, 19.5, "ATL", 21, 1, 10),
            ("Breece Hall", Position.RB, 19.0, "NYJ", 22, 3, 9),
            ("Jahmyr Gibbs", Position.RB, 18.5, "DET", 21, 2, 9),
            ("Jonathan Taylor", Position.RB, 18.0, "IND", 24, 3, 8),
            ("Austin Ekeler", Position.RB, 17.5, "WAS", 28, 3, 6),
            ("Derrick Henry", Position.RB, 17.0, "TEN", 29, 2, 6),
            ("Saquon Barkley", Position.RB, 16.5, "NYG", 26, 3, 7),
            ("Josh Jacobs", Position.RB, 16.0, "LV", 25, 2, 7),
            ("Tony Pollard", Position.RB, 15.5, "DAL", 26, 3, 6),
            ("Kenneth Walker III", Position.RB, 15.0, "SEA", 23, 2, 7),
            ("Rachaad White", Position.RB, 14.5, "TB", 24, 2, 7),
            ("James Cook", Position.RB, 14.0, "BUF", 24, 2, 7),
            ("Travis Etienne", Position.RB, 15.5, "JAX", 24, 2, 7),
            ("Kyren Williams", Position.RB, 14.5, "LAR", 23, 3, 7),
            ("De'Von Achane", Position.RB, 13.5, "MIA", 22, 4, 9),
            ("Isiah Pacheco", Position.RB, 13.0, "KC", 24, 3, 6),
            ("Rhamondre Stevenson", Position.RB, 12.5, "NE", 25, 2, 6),
            ("David Montgomery", Position.RB, 13.5, "DET", 26, 2, 6),
            ("Alvin Kamara", Position.RB, 14.0, "NO", 28, 2, 6),
            ("Joe Mixon", Position.RB, 13.0, "CIN", 27, 2, 5),
            
            # More WRs
            ("Puka Nacua", Position.WR, 18.0, "LAR", 22, 2, 9),
            ("Brandon Aiyuk", Position.WR, 17.5, "SF", 25, 2, 7),
            ("Terry McLaurin", Position.WR, 16.5, "WAS", 28, 2, 6),
            ("Calvin Ridley", Position.WR, 16.0, "JAX", 29, 2, 6),
            ("Michael Pittman Jr.", Position.WR, 15.5, "IND", 26, 2, 6),
            ("Zay Flowers", Position.WR, 14.5, "BAL", 23, 2, 8),
            ("Tank Dell", Position.WR, 13.5, "HOU", 24, 3, 8),
            ("Jordan Addison", Position.WR, 13.0, "MIN", 21, 2, 8),
            ("Quentin Johnston", Position.WR, 11.0, "LAC", 22, 3, 8),
            ("Rashee Rice", Position.WR, 12.5, "KC", 23, 2, 7),
            ("George Pickens", Position.WR, 13.5, "PIT", 22, 2, 7),
            ("Jaxon Smith-Njigba", Position.WR, 12.0, "SEA", 22, 2, 7),
            
            # TEs
            ("Travis Kelce", Position.TE, 18.5, "KC", 34, 2, 6),
            ("Sam LaPorta", Position.TE, 15.0, "DET", 22, 1, 9),
            ("Mark Andrews", Position.TE, 14.5, "BAL", 28, 3, 7),
            ("T.J. Hockenson", Position.TE, 13.5, "MIN", 26, 4, 7),
            ("George Kittle", Position.TE, 13.0, "SF", 30, 3, 6),
            ("Dallas Goedert", Position.TE, 12.0, "PHI", 28, 2, 6),
            ("Evan Engram", Position.TE, 11.5, "JAX", 29, 2, 5),
            ("Dalton Kincaid", Position.TE, 11.0, "BUF", 24, 2, 8),
            ("Kyle Pitts", Position.TE, 10.5, "ATL", 23, 2, 8),
            ("David Njoku", Position.TE, 10.0, "CLE", 27, 2, 6),
            ("Cole Kmet", Position.TE, 9.5, "CHI", 24, 2, 6),
            ("Luke Musgrave", Position.TE, 8.5, "GB", 23, 2, 7),
            
            # Kickers
            ("Justin Tucker", Position.K, 12.0, "BAL", 34, 1, 5),
            ("Harrison Butker", Position.K, 11.5, "KC", 28, 1, 5),
            ("Jake Elliott", Position.K, 11.0, "PHI", 28, 2, 5),
            ("Tyler Bass", Position.K, 10.5, "BUF", 26, 2, 5),
            ("Brandon Aubrey", Position.K, 11.5, "DAL", 28, 1, 6),
            ("Matt Gay", Position.K, 10.0, "IND", 29, 2, 5),
            
            # Defense
            ("49ers", Position.DEF, 11.0, "SF", 0, 1, 6),
            ("Cowboys", Position.DEF, 10.5, "DAL", 0, 1, 6),
            ("Jets", Position.DEF, 10.0, "NYJ", 0, 2, 6),
            ("Bills", Position.DEF, 9.5, "BUF", 0, 2, 6),
            ("Eagles", Position.DEF, 9.0, "PHI", 0, 2, 5),
            ("Steelers", Position.DEF, 8.5, "PIT", 0, 2, 5),
        ]
        
        # Create player objects
        players = {}
        for data in players_data:
            player = Player(
                name=data[0],
                position=data[1],
                projected_points=data[2],
                team_name=data[3],
                age=data[4],
                injury_risk=data[5],
                upside=data[6]
            )
            players[player.name] = player
        
        # Distribute players to teams (realistic draft distribution)
        roster_assignments = {
            "Your Team": [
                "Patrick Mahomes", "Bijan Robinson", "CeeDee Lamb", "Garrett Wilson",
                "Tony Pollard", "Drake London", "Sam LaPorta", "Brandon Aubrey", "49ers",
                "James Cook", "Zay Flowers", "Cole Kmet"
            ],
            "Gridiron Giants": [
                "Christian McCaffrey", "Joe Burrow", "A.J. Brown", "DeVonta Smith",
                "Josh Jacobs", "Terry McLaurin", "Dallas Goedert", "Justin Tucker", "Cowboys"
            ],
            "End Zone Warriors": [
                "Tyreek Hill", "Jalen Hurts", "Jonathan Taylor", "Chris Olave",
                "Rachaad White", "Calvin Ridley", "Evan Engram", "Harrison Butker", "Jets"
            ],
            "Touchdown Titans": [
                "Ja'Marr Chase", "Lamar Jackson", "Breece Hall", "Stefon Diggs",
                "Kenneth Walker III", "Michael Pittman Jr.", "Mark Andrews", "Jake Elliott", "Bills"
            ],
            "Blitz Brigade": [
                "Amon-Ra St. Brown", "Justin Herbert", "Jahmyr Gibbs", "Davante Adams",
                "David Montgomery", "Brandon Aiyuk", "George Kittle", "Tyler Bass", "Eagles"
            ],
            "Fantasy Kings": [
                "Dak Prescott", "Austin Ekeler", "Puka Nacua", "Tank Dell",
                "Kyren Williams", "Jordan Addison", "Dalton Kincaid", "Matt Gay", "Steelers"
            ],
            "Pigskin Prophets": [
                "Josh Allen", "Derrick Henry", "Garrett Wilson", "George Pickens",
                "Rhamondre Stevenson", "Zay Flowers", "Kyle Pitts", "Brandon Aubrey", "49ers"
            ],
            "Hail Mary Heroes": [
                "C.J. Stroud", "Saquon Barkley", "Drake London", "Quentin Johnston",
                "Isiah Pacheco", "Jaxon Smith-Njigba", "David Njoku", "Justin Tucker", "Cowboys"
            ],
            "Red Zone Raiders": [
                "Jordan Love", "Travis Etienne", "Terry McLaurin", "Rashee Rice",
                "De'Von Achane", "Jordan Addison", "Luke Musgrave", "Harrison Butker", "Jets"
            ],
            "Fourth Down Fighters": [
                "Anthony Richardson", "Joe Mixon", "Calvin Ridley", "George Pickens",
                "Alvin Kamara", "Quentin Johnston", "Cole Kmet", "Jake Elliott", "Bills"
            ],
            "Gridiron Gladiators": [
                "Tua Tagovailoa", "James Cook", "Michael Pittman Jr.", "Tank Dell",
                "Tony Pollard", "Jaxon Smith-Njigba", "Evan Engram", "Tyler Bass", "Eagles"
            ],
            "Championship Chasers": [
                "Brock Purdy", "Kenneth Walker III", "Brandon Aiyuk", "Zay Flowers",
                "Josh Jacobs", "Rashee Rice", "Dallas Goedert", "Matt Gay", "Steelers"
            ]
        }
        
        # Assign players to teams
        for team_name, player_names in roster_assignments.items():
            for player_name in player_names:
                if player_name in players:
                    self.league.add_player_to_team(team_name, players[player_name])
        
        print("Sample league created successfully!")
        print(f"Total teams: {len(self.league.teams)}")
        print(f"Your team: {self.league.get_my_team().name}")
    
    def find_best_trades(self, num_trades: int = 25) -> List[TradeEvaluation]:
        """
        Find and evaluate the best trades for your team.
        
        Args:
            num_trades: Number of top trades to return
            
        Returns:
            List of top TradeEvaluation objects
        """
        print("\n" + "="*60)
        print("FANTASY FOOTBALL TRADE OPTIMIZER")
        print("="*60)
        
        my_team = self.league.get_my_team()
        if not my_team:
            print("Error: No team set as 'my team'. Use set_my_team() first.")
            return []
        
        print(f"\nAnalyzing trades for: {my_team.name}")
        print(f"Current roster size: {len(my_team.roster)} players")
        print(f"Total projected points: {my_team.get_total_projected_points():.1f}")
        
        # Generate all possible trades
        all_trades = self.generator.generate_all_trades()
        
        if not all_trades:
            print("No valid trades found with current rosters.")
            return []
        
        # Evaluate all trades
        print("\nEvaluating trades...")
        evaluations = self.evaluator.evaluate_all_trades(all_trades)
        
        # Cache for later use
        self.cached_evaluations = evaluations
        
        print(f"Evaluated {len(evaluations)} trades")
        
        # Return top N trades
        top_trades = evaluations[:num_trades]
        
        return top_trades
    
    def display_top_trades(self, num_trades: int = 25, include_ai: bool = False):
        """
        Display the top recommended trades.
        
        Args:
            num_trades: Number of trades to display
            include_ai: Whether to include AI analysis
        """
        top_trades = self.find_best_trades(num_trades)
        
        if not top_trades:
            print("No trades to display.")
            return
        
        print("\n" + "="*60)
        print(f"TOP {len(top_trades)} RECOMMENDED TRADES")
        print("="*60)
        
        for rank, evaluation in enumerate(top_trades, 1):
            print(f"\n{'#'*60}")
            print(f"RANK #{rank}")
            print(f"Score: {evaluation.overall_score}/100")
            print(f"{'#'*60}")
            
            print(f"\nTrade Type: {evaluation.trade.trade_type}")
            print(f"Trade Partner: {evaluation.trade.other_team_name}")
            
            print(f"\n📥 YOUR TEAM RECEIVES:")
            for player in evaluation.trade.my_team_gains:
                print(f"   • {player.name} ({player.position.value})")
                print(f"     Projected: {player.projected_points:.1f} pts | Value: {player.get_value():.1f}")
            
            print(f"\n📤 YOUR TEAM GIVES:")
            for player in evaluation.trade.my_team_gives:
                print(f"   • {player.name} ({player.position.value})")
                print(f"     Projected: {player.projected_points:.1f} pts | Value: {player.get_value():.1f}")
            
            print(f"\n📊 IMPACT:")
            print(f"   Point Change: {evaluation.point_improvement:+.1f}")
            print(f"   Positional Fit: {evaluation.positional_fit_score}/100")
            print(f"   Value Score: {evaluation.value_score}/100")
            print(f"   Depth Impact: {evaluation.depth_score}/100")
            print(f"   Upside: {evaluation.upside_score}/100")
            print(f"   Risk Level: {evaluation.risk_score}/100 (higher = safer)")
            
            print(f"\n💡 WHY THIS TRADE:")
            for reason in evaluation.explanation[:5]:  # Show top 5 reasons
                print(f"   • {reason}")
            
            # Include AI analysis if requested
            if include_ai:
                print(f"\n🤖 AI ANALYSIS:")
                ai_analysis = self.ai_analyzer.analyze_trade_with_ai(
                    evaluation.trade, 
                    evaluation
                )
                print(f"   {ai_analysis}")
            
            print(f"\n➡️  Send this trade offer to: {evaluation.trade.other_team_name}")
        
        print(f"\n{'='*60}")
        print(f"Displayed {len(top_trades)} recommended trades")
        print(f"{'='*60}")
    
    def run(self, num_trades: int = 25):
        """
        Run the complete trade optimization workflow.
        
        This is the main entry point for users.
        
        Args:
            num_trades: Number of top trades to display
        """
        # Setup sample league (in real use, you'd input your own data)
        self.setup_sample_league()
        
        # Display league summary
        self.league.display_league_summary()
        
        # Find and display best trades
        self.display_top_trades(num_trades=num_trades, include_ai=False)


# =============================================================================
# SECTION 7: EXAMPLE USAGE AND DEMONSTRATION
# =============================================================================

def main():
    """
    Main function to demonstrate the trade optimizer.
    
    This shows how to use the optimizer step-by-step.
    """
    print("\n" + "="*70)
    print("FANTASY FOOTBALL TRADE OPTIMIZER - DEMONSTRATION")
    print("="*70)
    
    # Create optimizer instance
    optimizer = TradeOptimizer(league_size=12)
    
    # Run the complete workflow
    optimizer.run(num_trades=25)
    
    print("\n" + "="*70)
    print("DEMONSTRATION COMPLETE")
    print("="*70)
    print("""
NEXT STEPS:

1. To use with YOUR league data:
   - Replace setup_sample_league() with your own team/roster data
   - Or implement ESPN/data import (see documentation)

2. To enable AI analysis:
   - Get an OpenAI API key
   - Call: optimizer.ai_analyzer.enable_api("your-api-key")
   - Set include_ai=True in display_top_trades()

3. To customize scoring:
   - Modify weights in TradeEvaluator.evaluate_trade()
   - Adjust thresholds in TradeGenerator

4. For advanced features:
   - See the extension guide at the end of this file
""")


# =============================================================================
# SECTION 8: EXTENSION GUIDE (For Future Development)
# =============================================================================

"""
EXTENSION GUIDE
===============

This section explains how to extend the trade optimizer with additional features.

1. ADDING AUTOMATIC PLAYER RANKINGS
------------------------------------

To add automatic player rankings from external sources:

a) Install required packages:
   pip install requests beautifulsoup4

b) Create a player ranking importer:

```python
import requests
from bs4 import BeautifulSoup

class PlayerRankingImporter:
    def __init__(self):
        self.base_url = "https://www.fantasypros.com"
    
    def fetch_rankings(self, position: str) -> List[Dict]:
        '''Fetch rankings from FantasyPros'''
        url = f"{self.base_url}/nfl/rankings/{position}.php"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        rankings = []
        # Parse the HTML table (implementation depends on site structure)
        # Extract: rank, player_name, team, projected_points
        
        return rankings
    
    def update_league_projections(self, league: FantasyLeague):
        '''Update all player projections with latest rankings'''
        for position in ['QB', 'RB', 'WR', 'TE']:
            rankings = self.fetch_rankings(position)
            for rank_data in rankings:
                # Find matching player in league
                # Update their projected_points
                pass
```

c) Use in your workflow:
```python
importer = PlayerRankingImporter()
importer.update_league_projections(optimizer.league)
```


2. CONNECTING AN AI API (OpenAI)
---------------------------------

To enable real AI analysis:

a) Install OpenAI package:
   pip install openai

b) Update the AITradeAnalyzer class:

```python
from openai import OpenAI

class AITradeAnalyzer:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
    
    def analyze_trade_with_ai(self, trade, evaluation) -> str:
        prompt = self._create_ai_prompt(trade, evaluation)
        
        response = self.client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are an expert fantasy football analyst. Provide concise, actionable trade advice."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            max_tokens=400,
            temperature=0.7
        )
        
        return response.choices[0].message.content
```

c) Usage:
```python
api_key = "sk-your-openai-api-key"
optimizer.ai_analyzer = AITradeAnalyzer(api_key)
optimizer.display_top_trades(include_ai=True)
```


3. IMPORTING ESPN LEAGUE DATA
------------------------------

To import real league data from ESPN:

a) Install required packages:
   pip install espn-api

b) Create ESPN importer:

```python
from espn_api.football import League

class ESPNLeagueImporter:
    def __init__(self, league_id: int, year: int = 2024):
        self.league_id = league_id
        self.year = year
        self.espn_league = None
    
    def connect(self, swid: str, s2_cookie: str):
        '''Connect to ESPN league (requires authentication cookies)'''
        self.espn_league = League(
            league_id=self.league_id,
            year=self.year,
            swid=swid,
            s2=s2_cookie
        )
    
    def import_to_optimizer(self, optimizer: TradeOptimizer):
        '''Import ESPN league data into the optimizer'''
        if not self.espn_league:
            raise Exception("Not connected to ESPN league")
        
        # Clear existing teams
        optimizer.league.teams = {}
        
        # Import teams
        for espn_team in self.espn_league.teams:
            team_name = espn_team.owner
            optimizer.league.add_team(team_name)
            
            # Import roster
            for player in espn_team.roster:
                espn_position = Position(player.position)
                fantasy_player = Player(
                    name=player.name,
                    position=espn_position,
                    projected_points=player.projected_points,
                    team_name=player.nfl_team,
                    age=player.age if hasattr(player, 'age') else 0
                )
                optimizer.league.add_player_to_team(team_name, fantasy_player)
        
        # Set your team
        # Find your team owner name and set it
        optimizer.league.set_my_team("Your Team Owner Name")
```

c) Getting ESPN cookies:
   - Log into ESPN Fantasy in your browser
   - Open Developer Tools (F12)
   - Go to Application/Storage tab
   - Find cookies for espn.com
   - Copy 'SWID' and 'espn_s2' values

d) Usage:
```python
importer = ESPNLeagueImporter(league_id=12345, year=2024)
importer.connect(swid="{your-swid}", s2_cookie="your-s2-cookie")
importer.import_to_optimizer(optimizer)
```


4. ADDITIONAL ENHANCEMENTS
---------------------------

a) Trade negotiation simulator:
   - Simulate whether other teams would accept trades
   - Factor in their positional needs and roster construction

b) Waiver wire recommendations:
   - Suggest free agent pickups
   - Compare waiver adds vs trade targets

c) Dynasty mode support:
   - Add rookie draft pick valuation
   - Include long-term player value projections
   - Factor in contract situations

d) League-specific settings:
   - PPR vs standard scoring
   - Superflex leagues
   - Two-QB leagues
   - Custom roster requirements

e) Historical trade analysis:
   - Track past trade success rates
   - Learn from historical data
   - Identify trade patterns in your league


5. RUNNING THE PROGRAM
-----------------------

Method 1: Direct execution
```bash
python fantasy_football_optimizer.py
```

Method 2: Interactive Python
```python
from fantasy_football_optimizer import TradeOptimizer

optimizer = TradeOptimizer()
optimizer.run()
```

Method 3: With custom league data
```python
optimizer = TradeOptimizer(league_size=12)

# Add your teams
optimizer.league.add_team("My Team")
optimizer.league.add_team("Opponent 1")
# ... add all teams

# Add players to each team
player = Player("Patrick Mahomes", Position.QB, 28.5)
optimizer.league.add_player_to_team("My Team", player)
# ... add all players

# Set your team
optimizer.league.set_my_team("My Team")

# Run optimization
optimizer.display_top_trades(num_trades=25)
```


TROUBLESHOOTING
---------------

Q: No trades are being generated
A: Check that:
   - You have set your team with set_my_team()
   - Teams have enough players for trades
   - Player values meet minimum thresholds

Q: All trade scores are low
A: Consider:
   - Adjusting scoring weights in TradeEvaluator
   - Your league may have balanced rosters
   - Increase tolerance in value comparisons

Q: AI analysis not working
A: Verify:
   - You have a valid API key
   - Internet connection is active
   - API quota hasn't been exceeded


For questions or issues, refer to the inline comments in each section.
"""


if __name__ == "__main__":
    main()
