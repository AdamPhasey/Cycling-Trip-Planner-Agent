from src.tools.base import BaseTool, registry
from src.models.tools import BudgetInput, BudgetOutput, BudgetBreakdown


class EstimateBudgetTool(BaseTool):
    """Tool for estimating trip budget."""

    name = "estimate_budget"
    description = (
        "Estimate the budget for a cycling trip in a specific country. Returns "
        "daily and total costs broken down by category (accommodation, food, "
        "activities, transport, misc). Helps with financial planning."
    )
    input_model = BudgetInput
    output_model = BudgetOutput

    def execute(self, input_data: BudgetInput) -> BudgetOutput:
        """Return mock budget data."""
        country = input_data.destination_country.lower()
        num_days = input_data.num_days
        acc_type = input_data.accommodation_type
        meal_pref = input_data.meal_preference

        # Cost multipliers by country (relative to baseline)
        country_multipliers = {
            "germany": 1.2,
            "france": 1.3,
            "italy": 1.1,
            "spain": 0.9,
            "portugal": 0.8,
            "netherlands": 1.25,
            "poland": 0.6,
            "czech republic": 0.7,
            "switzerland": 1.8,
            "austria": 1.15,
        }
        multiplier = country_multipliers.get(country, 1.0)

        # Base daily costs (in EUR)
        accommodation_costs = {
            "camping": 15,
            "hostel": 30,
            "hotel": 80,
        }
        meal_costs = {
            "budget": 20,
            "mixed": 35,
            "restaurant": 60,
        }

        # Calculate daily costs
        acc_cost = accommodation_costs.get(acc_type, 30) * multiplier
        food_cost = meal_costs.get(meal_pref, 35) * multiplier
        activities_cost = 15 * multiplier if input_data.include_activities else 0
        transport_cost = 10 * multiplier  # Local transport, bike maintenance
        misc_cost = 10 * multiplier

        daily = BudgetBreakdown(
            accommodation=round(acc_cost, 2),
            food=round(food_cost, 2),
            activities=round(activities_cost, 2),
            transportation=round(transport_cost, 2),
            miscellaneous=round(misc_cost, 2),
        )

        total = BudgetBreakdown(
            accommodation=round(acc_cost * num_days, 2),
            food=round(food_cost * num_days, 2),
            activities=round(activities_cost * num_days, 2),
            transportation=round(transport_cost * num_days, 2),
            miscellaneous=round(misc_cost * num_days, 2),
        )

        # Determine budget level
        daily_total = acc_cost + food_cost + activities_cost + transport_cost + misc_cost
        if daily_total < 60:
            budget_level = "budget"
        elif daily_total < 120:
            budget_level = "moderate"
        else:
            budget_level = "comfortable"

        return BudgetOutput(
            destination_country=input_data.destination_country,
            num_days=num_days,
            currency="EUR",
            daily_budget=daily,
            total_budget=total,
            budget_level=budget_level,
        )


# Register the tool
registry.register(EstimateBudgetTool())
