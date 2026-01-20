"""
5G Digital Twin - Strategy Generator
Generates and customizes optimization strategies based on context
"""

import copy
import random
from typing import Dict, List, Optional
import uuid

from .strategy_templates import STRATEGY_TEMPLATES, EVENT_STRATEGY_MAPPING
from config.settings import STRATEGY_CONFIG, SLICE_PROFILES, EVENT_PROFILES


class StrategyGenerator:
    """
    Generates optimization strategies for digital twin simulations.
    Can create strategies from templates or generate custom variations.
    """

    def __init__(self):
        self.templates = STRATEGY_TEMPLATES
        self.event_mapping = EVENT_STRATEGY_MAPPING

    def generate_strategies(
        self,
        base_config: Dict,
        event_type: str = "normal",
        num_strategies: int = None,
        include_types: List[str] = None
    ) -> List[Dict]:
        """
        Generate multiple strategies for comparison.

        Args:
            base_config: Base configuration from intent-based system
            event_type: Type of event to optimize for
            num_strategies: Number of strategies to generate
            include_types: Specific strategy types to include

        Returns:
            List of strategy configurations
        """
        num_strategies = num_strategies or STRATEGY_CONFIG["num_strategies"]

        # Determine which strategy types to use
        if include_types:
            strategy_types = include_types
        else:
            # Get recommended strategies for event type
            recommended = self.event_mapping.get(event_type, ["balanced"])
            # Always include balanced plus event-specific recommendations
            strategy_types = list(set(["balanced"] + recommended))

        # Ensure we have enough strategies
        while len(strategy_types) < num_strategies:
            available = list(self.templates.keys())
            for st in available:
                if st not in strategy_types:
                    strategy_types.append(st)
                    break

        # Limit to requested number
        strategy_types = strategy_types[:num_strategies]

        # Generate strategies
        strategies = []
        for strategy_type in strategy_types:
            strategy = self.create_strategy(
                base_config=base_config,
                strategy_type=strategy_type,
                event_type=event_type
            )
            strategies.append(strategy)

        return strategies

    def create_strategy(
        self,
        base_config: Dict,
        strategy_type: str,
        event_type: str = "normal"
    ) -> Dict:
        """
        Create a single strategy by merging template with base config.

        Args:
            base_config: Base network configuration
            strategy_type: Type of strategy to create
            event_type: Event context for customization

        Returns:
            Complete strategy configuration
        """
        # Get template
        template = self.templates.get(strategy_type, self.templates["balanced"])
        strategy = copy.deepcopy(template)

        # Generate unique ID
        strategy["id"] = f"{strategy_type}_{str(uuid.uuid4())[:8]}"

        # Merge with base config
        strategy["base_config"] = copy.deepcopy(base_config)

        # Customize for event type
        strategy = self._customize_for_event(strategy, event_type)

        # Apply base config values
        strategy = self._apply_base_config(strategy, base_config)

        return strategy

    def _customize_for_event(self, strategy: Dict, event_type: str) -> Dict:
        """Customize strategy parameters based on event type"""
        event_profile = EVENT_PROFILES.get(event_type, EVENT_PROFILES["normal"])

        params = strategy.get("parameters", {})

        # Adjust resource allocation based on event
        if "resource_allocation" in params:
            user_mult = event_profile.get("user_multiplier", 1.0)

            # Scale bandwidth multiplier with user demand
            current_mult = params["resource_allocation"].get("bandwidth_multiplier", 1.0)
            params["resource_allocation"]["bandwidth_multiplier"] = (
                current_mult * min(1.5, 1 + (user_mult - 1) * 0.3)
            )

            # Adjust cell activation threshold for high-demand events
            if user_mult > 2.0:
                params["resource_allocation"]["cell_activation_threshold"] = min(
                    0.6,
                    params["resource_allocation"].get("cell_activation_threshold", 0.75)
                )

        # Adjust for latency-sensitive events
        latency_factor = event_profile.get("latency_factor", 1.0)
        if latency_factor < 1.0:  # Low latency required
            if "network_slice" in params:
                params["network_slice"]["priority_adjustment"] = (
                    params["network_slice"].get("priority_adjustment", 0) - 1
                )
            if "ran_configuration" in params:
                params["ran_configuration"]["scheduler"] = "strict_priority"

        strategy["parameters"] = params
        strategy["event_type"] = event_type

        return strategy

    def _apply_base_config(self, strategy: Dict, base_config: Dict) -> Dict:
        """Apply base configuration values to strategy"""
        params = strategy.get("parameters", {})

        # Apply slice configuration from base
        if "network_slice" in base_config:
            base_slice = base_config["network_slice"]
            if "network_slice" not in params:
                params["network_slice"] = {}

            # Inherit slice type
            params["network_slice"]["type"] = base_slice.get("type", "eMBB")

            # Apply bandwidth with strategy multiplier
            base_bw = base_slice.get("allocated_bandwidth", 100)
            multiplier = params.get("resource_allocation", {}).get("bandwidth_multiplier", 1.0)
            params["network_slice"]["allocated_bandwidth"] = base_bw * multiplier

            # Apply latency target
            params["network_slice"]["latency_target"] = base_slice.get("latency_target", 50)

        # Apply RAN configuration from base
        if "ran_configuration" in base_config:
            base_ran = base_config["ran_configuration"]
            if "ran_configuration" not in params:
                params["ran_configuration"] = {}

            # Inherit active cells with strategy adjustment
            base_cells = base_ran.get("active_cells", 20)
            threshold = params.get("resource_allocation", {}).get("cell_activation_threshold", 0.75)
            # Lower threshold means more cells activated
            cell_adjustment = 1 + (0.75 - threshold)
            params["ran_configuration"]["active_cells"] = int(base_cells * cell_adjustment)

        strategy["parameters"] = params
        return strategy

    def generate_variations(
        self,
        base_strategy: Dict,
        num_variations: int = 3,
        variation_factor: float = 0.2
    ) -> List[Dict]:
        """
        Generate variations of a base strategy for fine-tuning.

        Args:
            base_strategy: Strategy to vary
            num_variations: Number of variations to create
            variation_factor: How much to vary parameters (0-1)

        Returns:
            List of strategy variations
        """
        variations = []

        for i in range(num_variations):
            variation = copy.deepcopy(base_strategy)
            variation["id"] = f"{base_strategy['id']}_var{i}"
            variation["name"] = f"{base_strategy['name']} (Variation {i+1})"

            params = variation.get("parameters", {})

            # Vary resource allocation
            if "resource_allocation" in params:
                ra = params["resource_allocation"]
                if "bandwidth_multiplier" in ra:
                    ra["bandwidth_multiplier"] *= random.uniform(
                        1 - variation_factor,
                        1 + variation_factor
                    )
                if "cell_activation_threshold" in ra:
                    ra["cell_activation_threshold"] = max(0.5, min(0.95,
                        ra["cell_activation_threshold"] + random.uniform(
                            -variation_factor * 0.2,
                            variation_factor * 0.2
                        )
                    ))

            # Vary slice configuration
            if "network_slice" in params:
                ns = params["network_slice"]
                if "over_provisioning_factor" in ns:
                    ns["over_provisioning_factor"] *= random.uniform(
                        1 - variation_factor,
                        1 + variation_factor
                    )

            variation["parameters"] = params
            variations.append(variation)

        return variations

    def get_strategy_description(self, strategy: Dict) -> str:
        """Generate human-readable description of strategy"""
        params = strategy.get("parameters", {})
        goals = params.get("optimization_goals", {})

        desc_parts = [strategy.get("description", "")]

        # Resource description
        ra = params.get("resource_allocation", {})
        bw_mult = ra.get("bandwidth_multiplier", 1.0)
        if bw_mult > 1.2:
            desc_parts.append("High bandwidth allocation")
        elif bw_mult < 1.0:
            desc_parts.append("Conservative bandwidth allocation")

        # Goal descriptions
        if goals.get("minimize_latency"):
            desc_parts.append("Latency-optimized")
        if goals.get("minimize_energy"):
            desc_parts.append("Energy-efficient")
        if goals.get("maximize_throughput"):
            desc_parts.append("Throughput-maximized")
        if goals.get("maximize_availability"):
            desc_parts.append("High availability")

        return ". ".join(filter(None, desc_parts))

    def recommend_strategies(
        self,
        intent_data: Dict,
        num_recommendations: int = 3
    ) -> List[Dict]:
        """
        Recommend strategies based on parsed intent data.

        Args:
            intent_data: Parsed intent from intent-based system
            num_recommendations: Number of strategies to recommend

        Returns:
            List of recommended strategies with reasoning
        """
        recommendations = []

        # Extract intent characteristics
        intent_type = intent_data.get("intent_type", "general")
        priority = intent_data.get("priority", "medium")
        expected_users = intent_data.get("expected_users", 1000)
        quality_requirement = intent_data.get("quality_requirement", "standard")

        # Map to event type
        event_type_mapping = {
            "stadium_event": "stadium_event",
            "concert": "concert",
            "emergency": "emergency",
            "iot_deployment": "iot_deployment",
            "healthcare": "healthcare",
            "transportation": "transportation",
            "smart_factory": "smart_factory",
            "video_conferencing": "video_conferencing",
            "gaming": "gaming",
        }
        event_type = event_type_mapping.get(intent_type, "normal")

        # Get recommended strategy types
        recommended_types = self.event_mapping.get(event_type, ["balanced"])

        # Adjust based on priority
        if priority == "critical":
            if "resilient" not in recommended_types:
                recommended_types.insert(0, "resilient")
            if "latency_optimized" not in recommended_types:
                recommended_types.insert(1, "latency_optimized")
        elif priority == "low":
            if "energy_efficient" not in recommended_types:
                recommended_types.append("energy_efficient")

        # Adjust based on user count
        if expected_users > 10000:
            if "aggressive" not in recommended_types:
                recommended_types.insert(0, "aggressive")

        # Adjust based on quality
        if quality_requirement == "premium":
            if "aggressive" not in recommended_types:
                recommended_types.insert(0, "aggressive")
        elif quality_requirement == "economy":
            if "conservative" not in recommended_types:
                recommended_types.append("conservative")

        # Generate recommendations
        for strategy_type in recommended_types[:num_recommendations]:
            strategy = copy.deepcopy(self.templates.get(strategy_type, self.templates["balanced"]))
            strategy["recommendation_reason"] = self._get_recommendation_reason(
                strategy_type, intent_data
            )
            recommendations.append(strategy)

        return recommendations

    def _get_recommendation_reason(self, strategy_type: str, intent_data: Dict) -> str:
        """Generate reason for strategy recommendation"""
        reasons = {
            "conservative": "Suitable for maintaining SLA with minimal resource usage",
            "balanced": "Provides good trade-off between performance and cost",
            "aggressive": f"Recommended for high user demand ({intent_data.get('expected_users', 'unknown')} users)",
            "resilient": "Ensures high availability and quick failure recovery",
            "energy_efficient": "Optimizes for energy savings while meeting requirements",
            "latency_optimized": "Critical for real-time/low-latency applications",
        }
        return reasons.get(strategy_type, "General purpose optimization")
