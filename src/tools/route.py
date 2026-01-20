from src.tools.base import BaseTool, registry
from src.models.tools import RouteInput, RouteOutput, RouteWaypoint


class GetRouteTool(BaseTool):
    """Tool for getting cycling routes between locations."""

    name = "get_route"
    description = (
        "Get a cycling route between two locations. Returns waypoints, "
        "total distance, estimated duration, and route difficulty. "
        "Use this to plan the cycling path for the trip."
    )
    input_model = RouteInput
    output_model = RouteOutput

    def execute(self, input_data: RouteInput) -> RouteOutput:
        """Return mock route data."""
        # Generate mock waypoints based on start and end
        start = input_data.start_location
        end = input_data.end_location
        user_waypoints = input_data.waypoints

        # Create a series of waypoints
        waypoints = [
            RouteWaypoint(
                name=start,
                latitude=52.52,
                longitude=13.405,
                distance_from_start_km=0,
                elevation_m=34,
            )
        ]

        # Add user-specified waypoints
        base_distance = 0
        for i, wp in enumerate(user_waypoints):
            base_distance += 45
            waypoints.append(
                RouteWaypoint(
                    name=wp,
                    latitude=52.52 + (i + 1) * 0.5,
                    longitude=13.405 + (i + 1) * 0.3,
                    distance_from_start_km=base_distance,
                    elevation_m=50 + i * 20,
                )
            )

        # Add some intermediate points
        num_intermediate = 3
        total_distance = base_distance + 120 if user_waypoints else 250
        for i in range(1, num_intermediate + 1):
            dist = base_distance + (total_distance - base_distance) * i / (num_intermediate + 1)
            waypoints.append(
                RouteWaypoint(
                    name=f"Checkpoint {i}",
                    latitude=52.52 + 0.2 * i,
                    longitude=13.405 + 0.15 * i,
                    distance_from_start_km=round(dist, 1),
                    elevation_m=40 + i * 15,
                )
            )

        # Add end point
        waypoints.append(
            RouteWaypoint(
                name=end,
                latitude=52.52 + 1.0,
                longitude=13.405 + 0.8,
                distance_from_start_km=total_distance,
                elevation_m=55,
            )
        )

        # Sort by distance
        waypoints.sort(key=lambda w: w.distance_from_start_km)

        # Determine route type
        route_type = "bike_path" if input_data.prefer_bike_paths else "scenic"
        if not input_data.avoid_highways:
            route_type = "direct"

        # Estimate duration (assume 20 km/h average)
        duration = total_distance / 20

        # Determine difficulty based on total distance
        if total_distance < 100:
            difficulty = "easy"
        elif total_distance < 200:
            difficulty = "moderate"
        else:
            difficulty = "challenging"

        return RouteOutput(
            total_distance_km=total_distance,
            estimated_duration_hours=round(duration, 1),
            waypoints=waypoints,
            route_type=route_type,
            difficulty=difficulty,
        )


# Register the tool
registry.register(GetRouteTool())
