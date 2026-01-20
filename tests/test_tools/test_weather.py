import pytest
from datetime import date
from src.tools.weather import GetWeatherTool
from src.models.tools import WeatherInput, WeatherOutput


class TestGetWeatherTool:
    def setup_method(self):
        self.tool = GetWeatherTool()

    def test_tool_metadata(self):
        """Test tool has correct metadata."""
        assert self.tool.name == "get_weather"
        assert "weather" in self.tool.description.lower()

    def test_execute_basic_forecast(self):
        """Test basic weather forecast."""
        input_data = WeatherInput(
            location="Dresden",
            start_date=date(2024, 6, 15),
            end_date=date(2024, 6, 18),
        )
        result = self.tool.execute(input_data)

        assert isinstance(result, WeatherOutput)
        assert result.location == "Dresden"
        assert len(result.forecast) == 4  # 4 days

    def test_forecast_has_all_days(self):
        """Test forecast covers all requested days."""
        input_data = WeatherInput(
            location="Berlin",
            start_date=date(2024, 7, 1),
            end_date=date(2024, 7, 7),
        )
        result = self.tool.execute(input_data)

        assert len(result.forecast) == 7
        dates = [day.date for day in result.forecast]
        assert dates[0] == date(2024, 7, 1)
        assert dates[-1] == date(2024, 7, 7)

    def test_daily_weather_fields(self):
        """Test daily weather has all required fields."""
        input_data = WeatherInput(
            location="Prague",
            start_date=date(2024, 6, 15),
            end_date=date(2024, 6, 15),
        )
        result = self.tool.execute(input_data)
        day = result.forecast[0]

        assert day.condition in [
            "sunny", "partly_cloudy", "cloudy", "light_rain", "rainy"
        ]
        assert day.temperature_high_c > day.temperature_low_c
        assert 0 <= day.precipitation_chance <= 100
        assert day.wind_speed_kmh >= 0
        assert day.wind_direction in ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        assert day.cycling_rating in ["excellent", "good", "fair", "poor"]

    def test_consistent_results_for_same_location(self):
        """Test that same location produces consistent weather."""
        input_data = WeatherInput(
            location="Berlin",
            start_date=date(2024, 6, 15),
            end_date=date(2024, 6, 15),
        )
        result1 = self.tool.execute(input_data)
        result2 = self.tool.execute(input_data)

        assert result1.forecast[0].condition == result2.forecast[0].condition
        assert result1.forecast[0].temperature_high_c == result2.forecast[0].temperature_high_c
