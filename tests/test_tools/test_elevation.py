import pytest
from src.tools.elevation import GetElevationProfileTool
from src.models.tools import ElevationInput, ElevationOutput


class TestGetElevationProfileTool:
    def setup_method(self):
        self.tool = GetElevationProfileTool()

    def test_tool_metadata(self):
        """Test tool has correct metadata."""
        assert self.tool.name == "get_elevation_profile"
        assert "elevation" in self.tool.description.lower()

    def test_execute_basic_profile(self):
        """Test basic elevation profile."""
        input_data = ElevationInput(
            start_location="Berlin",
            end_location="Prague",
        )
        result = self.tool.execute(input_data)

        assert isinstance(result, ElevationOutput)
        assert len(result.profile) >= 2
        assert result.profile[0].location == "Berlin"
        assert result.profile[-1].location == "Prague"

    def test_execute_with_waypoints(self):
        """Test elevation profile with waypoints."""
        input_data = ElevationInput(
            start_location="Berlin",
            end_location="Prague",
            waypoints=["Dresden"],
        )
        result = self.tool.execute(input_data)

        locations = [p.location for p in result.profile]
        assert "Dresden" in locations

    def test_elevation_calculations(self):
        """Test elevation calculations are sensible."""
        input_data = ElevationInput(
            start_location="Munich",
            end_location="Vienna",
            waypoints=["Salzburg"],
        )
        result = self.tool.execute(input_data)

        assert result.total_ascent_m >= 0
        assert result.total_descent_m >= 0
        assert result.max_elevation_m >= result.min_elevation_m
        assert result.difficulty_rating in [
            "flat", "rolling", "hilly", "mountainous"
        ]

    def test_distance_increases_along_profile(self):
        """Test distances increase along the profile."""
        input_data = ElevationInput(
            start_location="A",
            end_location="B",
            waypoints=["C", "D"],
        )
        result = self.tool.execute(input_data)

        distances = [p.distance_km for p in result.profile]
        assert distances == sorted(distances)
        assert distances[0] == 0  # Start at 0
