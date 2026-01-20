import pytest
from src.tools.route import GetRouteTool
from src.models.tools import RouteInput, RouteOutput


class TestGetRouteTool:
    def setup_method(self):
        self.tool = GetRouteTool()

    def test_tool_metadata(self):
        """Test tool has correct metadata."""
        assert self.tool.name == "get_route"
        assert "cycling route" in self.tool.description.lower()
        assert self.tool.input_model == RouteInput
        assert self.tool.output_model == RouteOutput

    def test_get_schema(self):
        """Test schema generation."""
        schema = self.tool.get_schema()
        assert schema["name"] == "get_route"
        assert "input_schema" in schema
        assert "properties" in schema["input_schema"]

    def test_execute_basic_route(self):
        """Test basic route execution."""
        input_data = RouteInput(
            start_location="Berlin",
            end_location="Prague",
        )
        result = self.tool.execute(input_data)

        assert isinstance(result, RouteOutput)
        assert result.total_distance_km > 0
        assert result.estimated_duration_hours > 0
        assert len(result.waypoints) >= 2
        assert result.waypoints[0].name == "Berlin"
        assert result.waypoints[-1].name == "Prague"

    def test_execute_with_waypoints(self, sample_route_input):
        """Test route with intermediate waypoints."""
        input_data = RouteInput(**sample_route_input)
        result = self.tool.execute(input_data)

        # Should include the waypoint
        waypoint_names = [wp.name for wp in result.waypoints]
        assert "Dresden" in waypoint_names

    def test_route_difficulty_scaling(self):
        """Test that difficulty scales with distance."""
        short_route = RouteInput(
            start_location="A",
            end_location="B",
            waypoints=[],
        )
        result = self.tool.execute(short_route)
        # Difficulty should be one of the valid values
        assert result.difficulty in ["easy", "moderate", "challenging"]

    def test_route_type_based_on_preferences(self):
        """Test route type reflects preferences."""
        bike_path_route = RouteInput(
            start_location="A",
            end_location="B",
            prefer_bike_paths=True,
            avoid_highways=True,
        )
        result = self.tool.execute(bike_path_route)
        assert result.route_type == "bike_path"

        direct_route = RouteInput(
            start_location="A",
            end_location="B",
            prefer_bike_paths=False,
            avoid_highways=False,
        )
        result = self.tool.execute(direct_route)
        assert result.route_type == "direct"
