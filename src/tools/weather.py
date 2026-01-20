from datetime import timedelta
from src.tools.base import BaseTool, registry
from src.models.tools import WeatherInput, WeatherOutput, DailyWeather
import random


class GetWeatherTool(BaseTool):
    """Tool for getting weather forecasts."""

    name = "get_weather"
    description = (
        "Get weather forecast for a location over a date range. Returns daily "
        "conditions including temperature, precipitation chance, wind, and a "
        "cycling suitability rating. Essential for trip planning."
    )
    input_model = WeatherInput
    output_model = WeatherOutput

    def execute(self, input_data: WeatherInput) -> WeatherOutput:
        """Return mock weather data."""
        location = input_data.location
        start = input_data.start_date
        end = input_data.end_date

        # Use location hash for consistent "random" data per location
        loc_seed = sum(ord(c) for c in location)
        random.seed(loc_seed)

        conditions = ["sunny", "partly_cloudy", "cloudy", "light_rain", "rainy"]
        wind_directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

        forecast = []
        current_date = start
        day_num = 0

        while current_date <= end:
            # Generate weather based on seed + day offset
            random.seed(loc_seed + day_num)

            condition = random.choice(conditions)
            temp_high = random.randint(18, 28)
            temp_low = temp_high - random.randint(5, 10)
            precip = 0 if "sunny" in condition else random.randint(10, 80)
            wind = random.randint(5, 25)
            wind_dir = random.choice(wind_directions)

            # Determine cycling rating
            if condition == "sunny" and wind < 15:
                rating = "excellent"
            elif condition in ["sunny", "partly_cloudy"] and wind < 20:
                rating = "good"
            elif condition == "rainy" or wind > 25:
                rating = "poor"
            else:
                rating = "fair"

            forecast.append(
                DailyWeather(
                    date=current_date,
                    condition=condition,
                    temperature_high_c=temp_high,
                    temperature_low_c=temp_low,
                    precipitation_chance=precip,
                    wind_speed_kmh=wind,
                    wind_direction=wind_dir,
                    cycling_rating=rating,
                )
            )

            current_date += timedelta(days=1)
            day_num += 1

        return WeatherOutput(location=location, forecast=forecast)


# Register the tool
registry.register(GetWeatherTool())
