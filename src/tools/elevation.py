from src.tools.base import BaseTool, registry
from src.models.tools import ElevationInput, ElevationOutput, ElevationPoint


class GetElevationProfileTool(BaseTool):
    """Tool for getting elevation profile of a route."""

    name = "get_elevation_profile"
    description = (
        "Get the elevation profile for a cycling route. Returns elevation at "
        "key points, total ascent/descent, and difficulty rating. Use this to "
        "understand the terrain and plan appropriate daily distances."
    )
    input_model = ElevationInput
    output_model = ElevationOutput

    def execute(self, input_data: ElevationInput) -> ElevationOutput:
        """Return mock elevation data."""
        start = input_data.start_location
        end = input_data.end_location
        waypoints = input_data.waypoints

        # Build list of all points
        all_locations = [start] + waypoints + [end]
        num_points = len(all_locations)

        # Generate elevation profile
        # Use location names to create consistent elevation values
        profile = []
        total_distance = 0
        elevations = []

        for i, location in enumerate(all_locations):
            # Generate pseudo-random elevation based on location name
            loc_hash = sum(ord(c) for c in location)
            base_elevation = 100 + (loc_hash % 500)

            # Add some variation
            elevation = base_elevation + (i * 50) % 200

            distance = i * (250 / max(num_points - 1, 1))

            profile.append(
                ElevationPoint(
                    location=location,
                    distance_km=round(distance, 1),
                    elevation_m=elevation,
                )
            )
            elevations.append(elevation)

        # Calculate totals
        total_ascent = 0
        total_descent = 0
        for i in range(1, len(elevations)):
            diff = elevations[i] - elevations[i - 1]
            if diff > 0:
                total_ascent += diff
            else:
                total_descent += abs(diff)

        max_elev = max(elevations)
        min_elev = min(elevations)

        # Determine difficulty
        if total_ascent < 500:
            difficulty = "flat"
        elif total_ascent < 1000:
            difficulty = "rolling"
        elif total_ascent < 2000:
            difficulty = "hilly"
        else:
            difficulty = "mountainous"

        return ElevationOutput(
            profile=profile,
            total_ascent_m=total_ascent,
            total_descent_m=total_descent,
            max_elevation_m=max_elev,
            min_elevation_m=min_elev,
            difficulty_rating=difficulty,
        )


# Register the tool
registry.register(GetElevationProfileTool())
