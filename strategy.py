#!/usr/bin/env python3
"""
Strategy Engine - AI Strategy Implementations for Conquest of Delhi
Modular strategy implementations based on strategy guides.
"""

import random
from typing import List, Dict, Tuple

# Import from parent modules (will be resolved at runtime)
try:
    from game_logic import (
        GameState,
        Player,
        UnitType,
        TerrainType,
        Strategy,
        City,
        _establish_capital,
        _get_adjacent_neutral_cities,
        _get_adjacent_enemy_cities,
        _attempt_city_claim,
        _attempt_battle_with_deployment,
        _can_afford_and_spend,
        _calculate_army_power,
        GAME_META,
    )
except ImportError:
    # For standalone testing - these will be imported at runtime
    pass


class StrategyExecutor:
    """Main strategy execution class - routes to specific strategy implementations."""

    @staticmethod
    def execute_strategy(
        game_state: "GameState", player: "Player", strategy: "Strategy"
    ) -> List[str]:
        """Execute strategy based on player's dominant strategy."""
        if strategy == Strategy.ECONOMIC_RUSH:
            return EconomicRushStrategy.execute(game_state, player)
        elif strategy == Strategy.CENTRAL_PUSH:
            return CentralPushStrategy.execute(game_state, player)
        elif strategy == Strategy.TERRAIN_SPECIALIST:
            return TerrainSpecialistStrategy.execute(game_state, player)
        elif strategy == Strategy.BLUFF_MASTER:
            return BluffMasterStrategy.execute(game_state, player)
        else:
            # Fallback to economic rush
            return EconomicRushStrategy.execute(game_state, player)


class EconomicRushStrategy:
    """Economic Rush Strategy: Focus on rapid territorial expansion for 18+ cities victory."""

    @staticmethod
    def execute(game_state: "GameState", player: "Player") -> List[str]:
        """Execute Economic Rush strategy with hidden information awareness."""
        events = []

        # Phase 1: Early capital establishment
        if EconomicRushStrategy._should_establish_capital(player):
            _establish_capital(game_state, player, events)
            return events  # Focus on capital first

        # Phase 2: Deploy minimal deception (Economic Rush focuses on real expansion)
        events.extend(EconomicRushStrategy._deploy_minimal_deception(player))

        # Phase 3: Aggressive neutral city claiming
        events.extend(EconomicRushStrategy._expand_territory(game_state, player))

        # Phase 4: Build cost-effective armies
        events.extend(EconomicRushStrategy._build_armies(player))

        # Phase 5: Strategic battles against weak/uncertain targets
        events.extend(
            EconomicRushStrategy._conduct_cautious_battles(game_state, player)
        )

        return events

    @staticmethod
    def _should_establish_capital(player: "Player") -> bool:
        """Check if player should establish capital."""
        return (
            not player.capital_city
            and len(player.cities_controlled) >= 3
            and (player.gold + player.treasury) >= 20
        )

    @staticmethod
    def _deploy_minimal_deception(player: "Player") -> List[str]:
        """Deploy minimal dummy tokens to avoid appearing completely defenseless."""
        events = []

        # Economic Rush uses minimal deception (10% dummies)
        deception_plan = StrategyUtils.plan_deception_deployment(
            player, Strategy.ECONOMIC_RUSH
        )
        needed_dummies = deception_plan["dummy_tokens"]

        if needed_dummies > 0 and needed_dummies <= 2:  # Only minimal dummies
            player.units[UnitType.DUMMY] = (
                player.units.get(UnitType.DUMMY, 0) + needed_dummies
            )
            events.append(
                f"{player.name} deployed {needed_dummies} dummy tokens for basic concealment "
                f"(Economic Rush: minimal deception to avoid appearing defenseless)"
            )

        return events

    @staticmethod
    def _expand_territory(game_state: "GameState", player: "Player") -> List[str]:
        """Expand territory by claiming neutral cities with competitive awareness."""
        events = []
        adjacent_neutrals = _get_adjacent_neutral_cities(game_state, player)

        # Competitive analysis - prioritize based on threat from other players
        priority_neutrals = []
        for neutral_city in adjacent_neutrals:
            # Check if other players can also claim this city
            competing_players = 0
            for other_player in game_state.players:
                if other_player.player_id != player.player_id:
                    other_adjacent = _get_adjacent_neutral_cities(
                        game_state, other_player
                    )
                    if neutral_city in other_adjacent:
                        competing_players += 1

            # Prioritize contested cities to deny opponents
            priority = 10 - competing_players  # Lower number = higher priority
            priority_neutrals.append((neutral_city, priority))

        # Sort by priority (contested cities first)
        priority_neutrals.sort(key=lambda x: x[1])

        # Check competition level for adaptive claiming
        total_cities_controlled_by_others = sum(
            len(p.cities_controlled)
            for p in game_state.players
            if p.player_id != player.player_id
        )

        # Be more aggressive if falling behind
        player_cities = len(player.cities_controlled)
        avg_cities_others = total_cities_controlled_by_others / max(
            1, len(game_state.players) - 1
        )

        if player_cities < avg_cities_others - 2:
            # Falling behind - claim more cities
            max_claims = 4
            urgency_message = " (URGENT: falling behind in expansion)"
        elif player_cities > avg_cities_others + 3:
            # Ahead - claim fewer, focus on defense
            max_claims = 2
            urgency_message = " (maintaining lead)"
        else:
            # Competitive - normal expansion
            max_claims = 3
            urgency_message = ""

        claimed_count = 0
        for neutral_city, priority in priority_neutrals[:max_claims]:
            if _attempt_city_claim(game_state, player, neutral_city):
                current_count = len(player.cities_controlled)
                victory_conditions = GAME_META["victory_conditions"][
                    "territorial_control"
                ]
                target = victory_conditions["threshold"]
                remaining = target - current_count

                competition_note = ""
                if priority <= 8:  # City was contested
                    competition_note = f" (denied to {9-priority} competitors)"

                events.append(
                    f"{player.name} claimed {neutral_city.name} for economic expansion "
                    f"(Progress: {current_count}/{target}, {remaining} needed)"
                    f"{competition_note}{urgency_message}"
                )
                claimed_count += 1
            else:
                # Could not afford - log this critical information
                ring_costs = GAME_META["game_costs"]["city_claim"]["calculated_costs"]
                cost = ring_costs.get(f"ring_{neutral_city.ring}_cities", 10)
                events.append(
                    f"{player.name} could not afford {neutral_city.name} "
                    f"(Ring {neutral_city.ring}, cost: {cost} gold, available: {player.gold + player.treasury})"
                )

        # If we couldn't claim any cities due to cost, note this strategically important fact
        if claimed_count == 0 and priority_neutrals:
            events.append(
                f"{player.name} unable to expand due to insufficient funds "
                f"(Economic Rush stalled - need {priority_neutrals[0][0].ring * 10} gold minimum)"
            )

        return events

    @staticmethod
    def _build_armies(player: "Player") -> List[str]:
        """Build cost-effective armies."""
        events = []
        available_gold = player.gold + player.treasury

        if available_gold >= 8:
            # Economic Rush prioritizes Infantry and Archers
            units_to_buy = []
            if available_gold >= 6:
                units_to_buy.append((UnitType.INFANTRY, 3))
            if available_gold >= 4:
                units_to_buy.append((UnitType.ARCHERS, 2))

            for unit_type, count in units_to_buy:
                cost = count * GAME_META["unit_types"][unit_type.name.lower()]["cost"]
                if _can_afford_and_spend(player, cost):
                    player.units[unit_type] += count
                    events.append(
                        f"{player.name} recruited {count} {unit_type.name.lower()} "
                        f"for territorial control (Economic Rush: cost-effective expansion)"
                    )

        return events

    @staticmethod
    def _conduct_cautious_battles(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Conduct battles with caution due to hidden enemy strength."""
        events = []

        if player.capital_city and len(player.cities_controlled) >= 5:
            adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)

            for enemy_city in adjacent_enemies[:1]:  # Conservative approach
                # Check if we should scout first for uncertain targets
                if StrategyUtils.should_scout_before_attack(
                    game_state, player, enemy_city
                ):
                    if player.scout_tokens > 0:
                        player.scout_tokens -= 1
                        events.append(
                            f"{player.name} scouted {enemy_city.name} before potential attack "
                            f"(Economic Rush: gathering intelligence on enemy strength)"
                        )

                # Only attack if target appears weak even considering hidden information
                if StrategyUtils.is_weak_target(game_state, player, enemy_city):
                    if _attempt_battle_with_deployment(game_state, player, enemy_city):
                        current_count = len(player.cities_controlled)
                        events.append(
                            f"{player.name} captured {enemy_city.name} after careful assessment "
                            f"(Economic Rush: {current_count}/18 cities for victory)"
                        )
                        break
                else:
                    # Skip attack due to uncertainty about enemy strength
                    visible_tokens = StrategyUtils.get_visible_token_count_at_city(
                        enemy_city,
                        next(
                            p
                            for p in game_state.players
                            if p.player_id == enemy_city.controller
                        ),
                    )
                    events.append(
                        f"{player.name} avoided attacking {enemy_city.name} "
                        f"(Economic Rush: {visible_tokens} enemy tokens, strength uncertain)"
                    )

        return events


class CentralPushStrategy:
    """Central Push Strategy: Focus on Delhi conquest via Ring 1 control."""

    @staticmethod
    def execute(game_state: "GameState", player: "Player") -> List[str]:
        """Execute Central Push strategy."""
        events = []

        # Phase 1: Establish capital in Ring 2
        if CentralPushStrategy._should_establish_capital(game_state, player):
            _establish_capital(game_state, player, events)
            events.append(
                f"{player.name} established capital for Delhi assault preparation"
            )
            return events

        # Phase 2: Build high-power military units
        events.extend(CentralPushStrategy._build_elite_armies(player))

        # Phase 3: Target Ring 1 cities
        events.extend(CentralPushStrategy._target_ring_1(game_state, player))

        # Phase 4: Delhi assault
        events.extend(CentralPushStrategy._attempt_delhi_conquest(game_state, player))

        return events

    @staticmethod
    def _should_establish_capital(game_state: "GameState", player: "Player") -> bool:
        """Check if player should establish capital."""
        if (
            not player.capital_city
            and len(player.cities_controlled) >= 2
            and (player.gold + player.treasury) >= 25
        ):
            # Check if player has Ring 2 cities
            ring_2_cities = [
                city
                for city in player.cities_controlled
                if game_state.cities[city].ring == 2
            ]
            return bool(ring_2_cities)
        return False

    @staticmethod
    def _build_elite_armies(player: "Player") -> List[str]:
        """Build high-power military units."""
        events = []
        available_gold = player.gold + player.treasury

        if available_gold >= 10:
            units_to_buy = []
            # Prioritize Artillery and Infantry
            if available_gold >= 15:
                units_to_buy.append((UnitType.ARTILLERY, 3))
            elif available_gold >= 10:
                units_to_buy.append((UnitType.ARTILLERY, 2))

            if available_gold >= 6:
                units_to_buy.append((UnitType.INFANTRY, 3))

            for unit_type, count in units_to_buy:
                cost = count * GAME_META["unit_types"][unit_type.name.lower()]["cost"]
                if _can_afford_and_spend(player, cost):
                    player.units[unit_type] += count
                    events.append(
                        f"{player.name} recruited {count} {unit_type.name.lower()} "
                        f"for Delhi assault (Central Push: building elite armies)"
                    )

        return events

    @staticmethod
    def _target_ring_1(game_state: "GameState", player: "Player") -> List[str]:
        """Target Ring 1 cities aggressively."""
        events = []

        if player.capital_city:
            ring_1_controlled = sum(
                1
                for city_name in player.cities_controlled
                if game_state.cities[city_name].ring == 1
            )

            if ring_1_controlled < 2:
                adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)
                ring_1_targets = [city for city in adjacent_enemies if city.ring == 1]

                for ring_1_city in ring_1_targets[:1]:
                    if _attempt_battle_with_deployment(game_state, player, ring_1_city):
                        ring_1_controlled += 1
                        events.append(
                            f"{player.name} captured Ring 1 city {ring_1_city.name} "
                            f"(Central Push: {ring_1_controlled}/2 Ring 1 cities for Delhi access)"
                        )
                        break

        return events

    @staticmethod
    def _attempt_delhi_conquest(game_state: "GameState", player: "Player") -> List[str]:
        """Attempt to conquer Delhi if prerequisites are met."""
        events = []

        total_cities = len(player.cities_controlled)
        ring_1_controlled = sum(
            1
            for city_name in player.cities_controlled
            if game_state.cities[city_name].ring == 1
        )

        if (
            total_cities >= 12
            and ring_1_controlled >= 2
            and (player.gold + player.treasury) >= 50
        ):

            # Check if Delhi is adjacent
            adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)
            if "Delhi" in [city.name for city in adjacent_enemies]:
                delhi_city = next(
                    city for city in game_state.cities.values() if city.name == "Delhi"
                )
                if _attempt_battle_with_deployment(game_state, player, delhi_city):
                    events.append(
                        f"{player.name} CONQUERED DELHI! (Central Push: Instant Victory!)"
                    )

        return events


class TerrainSpecialistStrategy:
    """Terrain Specialist Strategy: Focus on terrain-optimized armies for Battle Master victory."""

    @staticmethod
    def execute(game_state: "GameState", player: "Player") -> List[str]:
        """Execute Terrain Specialist strategy."""
        events = []

        # Phase 1: Analyze terrain and establish capital
        if TerrainSpecialistStrategy._should_establish_capital(game_state, player):
            events.extend(
                TerrainSpecialistStrategy._establish_specialized_capital(
                    game_state, player
                )
            )

        # Phase 2: Build terrain-optimized armies
        events.extend(
            TerrainSpecialistStrategy._build_specialized_armies(game_state, player)
        )

        # Phase 3: Seek battles on favorable terrain
        events.extend(
            TerrainSpecialistStrategy._seek_favorable_battles(game_state, player)
        )

        return events

    @staticmethod
    def _should_establish_capital(game_state: "GameState", player: "Player") -> bool:
        """Check if player should establish capital."""
        return (
            not player.capital_city
            and len(player.cities_controlled) >= 2
            and (player.gold + player.treasury) >= 20
        )

    @staticmethod
    def _establish_specialized_capital(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Establish capital based on terrain analysis."""
        events = []
        terrain_counts = StrategyUtils.analyze_player_terrain(game_state, player)
        dominant_terrain = (
            max(terrain_counts.keys(), key=lambda t: terrain_counts[t])
            if terrain_counts
            else None
        )

        _establish_capital(game_state, player, events)
        if dominant_terrain:
            events.append(
                f"{player.name} established capital for {dominant_terrain.name.lower()} "
                f"specialization (Terrain Specialist: optimizing for dominant terrain)"
            )

        return events

    @staticmethod
    def _build_specialized_armies(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Build armies optimized for player's dominant terrain."""
        events = []
        available_gold = player.gold + player.treasury

        if available_gold >= 8:
            terrain_counts = StrategyUtils.analyze_player_terrain(game_state, player)
            dominant_terrain = (
                max(terrain_counts.keys(), key=lambda t: terrain_counts[t])
                if terrain_counts
                else None
            )

            if dominant_terrain:
                optimal_units = StrategyUtils.get_optimal_units_for_terrain(
                    dominant_terrain
                )
                for unit_type, count in optimal_units:
                    cost = (
                        count * GAME_META["unit_types"][unit_type.name.lower()]["cost"]
                    )
                    if _can_afford_and_spend(player, cost):
                        player.units[unit_type] += count
                        terrain_name = dominant_terrain.name.lower()
                        events.append(
                            f"{player.name} recruited {count} {unit_type.name.lower()} "
                            f"optimized for {terrain_name} "
                            f"(Terrain Specialist: effective on {terrain_name})"
                        )

        return events

    @staticmethod
    def _seek_favorable_battles(game_state: "GameState", player: "Player") -> List[str]:
        """Seek battles on favorable terrain for Battle Master victory."""
        events = []

        if player.capital_city:
            battle_target = GAME_META["victory_conditions"]["battle_master"][
                "threshold"
            ]
            battles_needed = battle_target - player.battles_won

            if battles_needed > 0:
                adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)
                favorable_targets = StrategyUtils.get_favorable_terrain_targets(
                    game_state, player, adjacent_enemies
                )

                for enemy_city in favorable_targets[:2]:
                    if _attempt_battle_with_deployment(game_state, player, enemy_city):
                        remaining = battle_target - player.battles_won
                        terrain_name = (
                            enemy_city.terrain.name.lower()
                            if enemy_city.terrain
                            else "neutral"
                        )
                        events.append(
                            f"{player.name} won battle for {enemy_city.name} on "
                            f"favorable {terrain_name} terrain "
                            f"(Terrain Specialist: {player.battles_won}/{battle_target} battles, "
                            f"{remaining} needed)"
                        )
                        if player.battles_won >= battle_target:
                            events.append(
                                f"{player.name} achieved Battle Master victory!"
                            )
                            break

        return events


class BluffMasterStrategy:
    """Bluff Master Strategy: Use deception and adapt to any victory condition."""

    @staticmethod
    def execute(game_state: "GameState", player: "Player") -> List[str]:
        """Execute Bluff Master strategy with extensive deception and hidden information warfare."""
        events = []

        # Phase 1: Build deception infrastructure
        if BluffMasterStrategy._should_establish_capital(player):
            _establish_capital(game_state, player, events)
            events.append(
                f"{player.name} established capital for deception operations (Bluff Master)"
            )

        # Phase 2: Deploy extensive dummy units for deception (PRIMARY FOCUS)
        events.extend(BluffMasterStrategy._deploy_extensive_deception(player))

        # Phase 3: Hide real forces among dummies
        events.extend(BluffMasterStrategy._deploy_hidden_real_forces(player))

        # Phase 4: Adaptive victory pursuit based on opponents' visible strength
        events.extend(BluffMasterStrategy._adaptive_victory_pursuit(game_state, player))

        # Phase 5: Psychological warfare through misdirection
        events.extend(
            BluffMasterStrategy._psychological_misdirection(game_state, player)
        )

        return events

    @staticmethod
    def _should_establish_capital(player: "Player") -> bool:
        """Check if player should establish capital."""
        return (
            not player.capital_city
            and len(player.cities_controlled) >= 2
            and (player.gold + player.treasury) >= 15
        )

    @staticmethod
    def _deploy_extensive_deception(player: "Player") -> List[str]:
        """Deploy extensive dummy units for maximum deception (40% of total army)."""
        events = []

        # Bluff Master aims for 40% dummy ratio
        deception_plan = StrategyUtils.plan_deception_deployment(
            player, Strategy.BLUFF_MASTER
        )
        needed_dummies = deception_plan["dummy_tokens"]

        if needed_dummies > 0:
            # Deploy dummies in batches to confuse enemies
            batch_size = min(5, needed_dummies)
            player.units[UnitType.DUMMY] = (
                player.units.get(UnitType.DUMMY, 0) + batch_size
            )

            current_dummies = player.units[UnitType.DUMMY]
            total_units = sum(player.units.values())
            dummy_percentage = (
                (current_dummies / total_units) * 100 if total_units > 0 else 0
            )

            events.append(
                f"{player.name} deployed {batch_size} dummy tokens for psychological warfare "
                f"(Bluff Master: {dummy_percentage:.0f}% of army now consists of decoys)"
            )

        return events

    @staticmethod
    def _deploy_hidden_real_forces(player: "Player") -> List[str]:
        """Deploy real units mixed with dummies to hide true strength."""
        events = []
        available_gold = player.gold + player.treasury

        if available_gold >= 6:
            # Mix real unit purchases with dummy deployment
            unit_types = [UnitType.INFANTRY, UnitType.ARCHERS, UnitType.CAVALRY]
            chosen_type = random.choice(unit_types)
            units_to_buy = min(
                2,
                available_gold
                // GAME_META["unit_types"][chosen_type.name.lower()]["cost"],
            )

            if units_to_buy > 0:
                unit_cost = GAME_META["unit_types"][chosen_type.name.lower()]["cost"]
                cost = units_to_buy * unit_cost
                if _can_afford_and_spend(player, cost):
                    player.units[chosen_type] += units_to_buy

                    # Also deploy additional dummies to hide the real purchase
                    extra_dummies = random.randint(1, 3)
                    player.units[UnitType.DUMMY] = (
                        player.units.get(UnitType.DUMMY, 0) + extra_dummies
                    )

                    events.append(
                        f"{player.name} secretly recruited {units_to_buy} {chosen_type.name.lower()} units "
                        f"and deployed {extra_dummies} additional dummies for concealment "
                        f"(Bluff Master: hiding real strength among decoys)"
                    )

        return events

    @staticmethod
    def _psychological_misdirection(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Use token deployment to mislead enemies about strategic intentions."""
        events = []

        # Analyze enemy positions and create misdirection
        all_enemies = []
        for other_player in game_state.players:
            if other_player.player_id != player.player_id:
                all_enemies.extend(other_player.cities_controlled)

        if all_enemies:
            # Create false army concentrations to misdirect enemy attention
            # This simulates deploying visible dummy stacks in misleading locations
            dummy_deployments = random.randint(2, 4)
            total_visible_tokens = sum(player.units.values())

            events.append(
                f"{player.name} created {dummy_deployments} false army concentrations "
                f"with {total_visible_tokens} total visible tokens "
                f"(Bluff Master: enemies cannot distinguish {player.units.get(UnitType.DUMMY, 0)} dummies from real units)"
            )

        return events

    @staticmethod
    def _adaptive_victory_pursuit(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Analyze enemy strengths and adapt to the most achievable victory condition."""
        events = []

        # Analyze victory progress
        cities_controlled = len(player.cities_controlled)
        battles_won = player.battles_won
        territorial_target = GAME_META["victory_conditions"]["territorial_control"][
            "threshold"
        ]
        battle_target = GAME_META["victory_conditions"]["battle_master"]["threshold"]

        territorial_progress = cities_controlled / territorial_target
        battle_progress = battles_won / battle_target

        # Assess enemy strength through visible information only
        enemy_threat_level = BluffMasterStrategy._assess_enemy_threat(
            game_state, player
        )

        # Adapt strategy based on threat assessment and progress
        if enemy_threat_level == "low":
            # Enemies appear weak - pursue aggressive expansion
            events.extend(
                BluffMasterStrategy._pursue_aggressive_expansion(game_state, player)
            )
        elif territorial_progress > battle_progress:
            # Territorial victory seems closer
            events.extend(
                BluffMasterStrategy._pursue_stealthy_territorial_victory(
                    game_state, player
                )
            )
        else:
            # Battle victory might be achievable through surprise attacks
            events.extend(
                BluffMasterStrategy._pursue_surprise_battle_victory(game_state, player)
            )

        return events

    @staticmethod
    def _assess_enemy_threat(game_state: "GameState", player: "Player") -> str:
        """Assess enemy threat level based on visible token counts only."""
        total_enemy_visible_tokens = 0
        enemy_count = 0

        for other_player in game_state.players:
            if other_player.player_id != player.player_id:
                enemy_count += 1
                for city_name in other_player.cities_controlled:
                    city = game_state.cities[city_name]
                    visible_tokens = StrategyUtils.get_visible_token_count_at_city(
                        city, other_player
                    )
                    total_enemy_visible_tokens += visible_tokens

        if enemy_count == 0:
            return "none"

        avg_enemy_tokens = total_enemy_visible_tokens / enemy_count
        player_tokens = sum(player.units.values())

        if avg_enemy_tokens < player_tokens * 0.5:
            return "low"
        elif avg_enemy_tokens < player_tokens * 0.8:
            return "moderate"
        else:
            return "high"

    @staticmethod
    def _pursue_stealthy_territorial_victory(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Focus on territorial expansion while maintaining deception."""
        events = []
        adjacent_neutrals = _get_adjacent_neutral_cities(game_state, player)
        territorial_target = GAME_META["victory_conditions"]["territorial_control"][
            "threshold"
        ]

        for neutral_city in adjacent_neutrals[:2]:
            if _attempt_city_claim(game_state, player, neutral_city):
                cities_controlled = len(player.cities_controlled)
                remaining = territorial_target - cities_controlled
                events.append(
                    f"{player.name} quietly claimed {neutral_city.name} through misdirection "
                    f"(Bluff Master: {cities_controlled}/{territorial_target} cities, {remaining} remaining)"
                )

        return events

    @staticmethod
    def _pursue_surprise_battle_victory(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Focus on surprise battles using hidden strength."""
        events = []

        if player.capital_city:
            adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)
            battle_target = GAME_META["victory_conditions"]["battle_master"][
                "threshold"
            ]

            for enemy_city in adjacent_enemies[:1]:
                # Attack targets that appear strong but might be mostly dummies
                defender = next(
                    p
                    for p in game_state.players
                    if p.player_id == enemy_city.controller
                )
                estimated_dummy_ratio = StrategyUtils.estimate_dummy_ratio(
                    game_state, defender
                )

                if estimated_dummy_ratio > 0.2:  # Target likely using dummies
                    if _attempt_battle_with_deployment(game_state, player, enemy_city):
                        remaining = battle_target - player.battles_won
                        events.append(
                            f"{player.name} won surprise battle against {enemy_city.name} "
                            f"(Bluff Master: enemy's {estimated_dummy_ratio:.0%} dummy ratio revealed, "
                            f"{player.battles_won}/{battle_target} battles, {remaining} remaining)"
                        )
                        break

        return events

    @staticmethod
    def _pursue_aggressive_expansion(
        game_state: "GameState", player: "Player"
    ) -> List[str]:
        """Pursue aggressive expansion when enemies appear weak."""
        events = []

        # Claim multiple neutral cities
        adjacent_neutrals = _get_adjacent_neutral_cities(game_state, player)
        for neutral_city in adjacent_neutrals[:3]:  # More aggressive than usual
            if _attempt_city_claim(game_state, player, neutral_city):
                events.append(
                    f"{player.name} aggressively claimed {neutral_city.name} "
                    f"(Bluff Master: exploiting enemy weakness while maintaining deception)"
                )

        # Also attempt opportunistic battles
        if player.capital_city:
            adjacent_enemies = _get_adjacent_enemy_cities(game_state, player)
            for enemy_city in adjacent_enemies[:1]:
                if StrategyUtils.is_weak_target(game_state, player, enemy_city):
                    if _attempt_battle_with_deployment(game_state, player, enemy_city):
                        events.append(
                            f"{player.name} captured {enemy_city.name} in opportunistic attack "
                            f"(Bluff Master: striking while maintaining strategic ambiguity)"
                        )
                        break

        return events


class StrategyUtils:
    """Utility functions shared across all strategies."""

    @staticmethod
    def is_weak_target(
        game_state: "GameState", attacker: "Player", target_city: "City"
    ) -> bool:
        """Determine if a target city appears weakly defended based on visible information only."""
        if not target_city.controller:
            return True

        # IMPORTANT: In real game, players only see TOKEN COUNT, not composition or strength
        # This simulation estimates strength based on visible token count and uncertainty

        defender = next(
            p for p in game_state.players if p.player_id == target_city.controller
        )

        # Get visible token count (what the attacking player would actually see)
        visible_token_count = StrategyUtils.get_visible_token_count_at_city(
            target_city, defender
        )

        # Apply uncertainty - assume up to 70% of tokens might be real units
        estimated_real_strength_high = visible_token_count * 0.7  # Optimistic estimate

        # Calculate attacker's actual strength
        attacker_power = _calculate_army_power(
            attacker, target_city.terrain, is_attacking=True
        )

        # Consider it "weak" only if attacker is confident they can win even in worst-case scenario
        # (i.e., even if most enemy tokens are real units)
        estimated_enemy_power_high = estimated_real_strength_high * 2  # Rough estimate

        # Attack only if confident of victory (2x advantage needed due to uncertainty)
        return attacker_power >= (estimated_enemy_power_high * 2)

    @staticmethod
    def get_visible_token_count_at_city(city: "City", controller: "Player") -> int:
        """Get the number of tokens visible to enemies at a city (simulation approximation)."""
        # In a real game, this would be the visible token count
        # For simulation, we'll estimate based on actual units the player has
        if not controller:
            return 0

        # Estimate tokens deployed to this city (simplified for simulation)
        total_units = sum(controller.units.values())
        # Assume units are distributed across controlled cities
        cities_controlled = len(controller.cities_controlled)
        if cities_controlled == 0:
            return 0

        estimated_tokens_per_city = max(1, total_units // cities_controlled)
        return estimated_tokens_per_city

    @staticmethod
    def should_scout_before_attack(
        game_state: "GameState", player: "Player", target_city: "City"
    ) -> bool:
        """Determine if player should use scout token before attacking uncertain target."""
        if player.scout_tokens <= 0:
            return False

        if not target_city.controller:
            return False  # No need to scout neutral cities

        # Scout if target appears heavily defended but uncertain
        visible_tokens = StrategyUtils.get_visible_token_count_at_city(
            target_city,
            next(
                p for p in game_state.players if p.player_id == target_city.controller
            ),
        )

        # Scout targets with 3+ visible tokens (uncertainty is dangerous)
        return visible_tokens >= 3

    @staticmethod
    def estimate_dummy_ratio(game_state: "GameState", target_player: "Player") -> float:
        """Estimate what percentage of enemy tokens might be dummies based on strategy."""
        # Different strategies use dummies differently
        strategy_weights = target_player.strategy_weights

        bluff_weight = strategy_weights.get(Strategy.BLUFF_MASTER, 0)

        # Bluff Master players use more dummies
        if bluff_weight > 0.5:
            return 0.4  # Assume 40% dummies for Bluff Masters
        elif bluff_weight > 0.25:
            return 0.2  # Moderate dummy usage
        else:
            return 0.1  # Minimal dummy usage for other strategies

    @staticmethod
    def plan_deception_deployment(
        player: "Player", strategy: "Strategy"
    ) -> Dict[str, int]:
        """Plan how to deploy dummy tokens for maximum deception effect."""
        deception_plan: Dict[str, int] = {"dummy_tokens": 0}

        # Calculate current dummy deployment
        current_dummies = player.units.get(UnitType.DUMMY, 0)
        total_real_units = sum(
            count
            for unit_type, count in player.units.items()
            if unit_type != UnitType.DUMMY
        )

        # Strategy-specific deception ratios
        if strategy == Strategy.BLUFF_MASTER:
            target_dummy_ratio = 0.4  # 40% dummies
        elif strategy == Strategy.ECONOMIC_RUSH:
            target_dummy_ratio = 0.1  # Minimal dummies (focus on real expansion)
        elif strategy == Strategy.CENTRAL_PUSH:
            target_dummy_ratio = 0.2  # Moderate dummies (misdirect from Delhi plans)
        else:  # TERRAIN_SPECIALIST
            target_dummy_ratio = 0.15  # Some dummies to hide unit specialization

        target_dummies = max(2, int(total_real_units * target_dummy_ratio))
        needed_dummies = max(0, target_dummies - current_dummies)

        deception_plan["dummy_tokens"] = needed_dummies
        return deception_plan

    @staticmethod
    def analyze_player_terrain(
        game_state: "GameState", player: "Player"
    ) -> Dict["TerrainType", int]:
        """Analyze the terrain distribution of a player's controlled cities."""
        terrain_counts = {}
        for city_name in player.cities_controlled:
            city = game_state.cities[city_name]
            if city.terrain:
                terrain_counts[city.terrain] = terrain_counts.get(city.terrain, 0) + 1
        return terrain_counts

    @staticmethod
    def get_optimal_units_for_terrain(
        terrain: "TerrainType",
    ) -> List[Tuple["UnitType", int]]:
        """Get optimal unit composition for a specific terrain type."""
        if terrain == TerrainType.PLAINS:
            return [(UnitType.ARTILLERY, 2), (UnitType.ARCHERS, 2)]
        elif terrain == TerrainType.FOREST:
            return [(UnitType.INFANTRY, 3), (UnitType.ARCHERS, 1)]
        elif terrain == TerrainType.HILLS:
            return [(UnitType.INFANTRY, 2), (UnitType.ARCHERS, 2)]
        elif terrain == TerrainType.DESERT:
            return [(UnitType.CAVALRY, 2), (UnitType.ARCHERS, 1)]
        else:
            return [(UnitType.INFANTRY, 2), (UnitType.ARCHERS, 1)]

    @staticmethod
    def get_favorable_terrain_targets(
        game_state: "GameState", player: "Player", enemy_cities: List["City"]
    ) -> List["City"]:
        """Filter enemy cities to those on favorable terrain for the player's army."""
        favorable_targets = []
        player_terrain = StrategyUtils.analyze_player_terrain(game_state, player)
        dominant_terrain = (
            max(player_terrain.keys(), key=lambda t: player_terrain[t])
            if player_terrain
            else None
        )

        for city in enemy_cities:
            if city.terrain == dominant_terrain:
                favorable_targets.append(city)

        return favorable_targets if favorable_targets else enemy_cities
