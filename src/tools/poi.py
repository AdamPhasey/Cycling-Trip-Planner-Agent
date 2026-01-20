from src.tools.base import BaseTool, registry
from src.models.tools import POIInput, POIOutput, PointOfInterest


class GetPointsOfInterestTool(BaseTool):
    """Tool for finding points of interest along the route."""

    name = "get_points_of_interest"
    description = (
        "Find points of interest (restaurants, cafes, attractions, bike shops) "
        "near a location. Useful for planning rest stops, meals, and sightseeing "
        "during cycling trips."
    )
    input_model = POIInput
    output_model = POIOutput

    def execute(self, input_data: POIInput) -> POIOutput:
        """Return mock POI data."""
        location = input_data.location
        categories = input_data.categories

        # Mock POI database
        all_pois = [
            PointOfInterest(
                name=f"Cyclist's Cafe {location}",
                category="cafe",
                description="Popular stop for cyclists with outdoor seating and bike racks",
                address=f"12 Pedal Street, {location}",
                rating=4.6,
                distance_km=0.3,
                opening_hours="07:00-18:00",
            ),
            PointOfInterest(
                name=f"Local Bistro",
                category="restaurant",
                description="Traditional local cuisine with generous portions",
                address=f"45 Main Square, {location}",
                rating=4.4,
                distance_km=0.5,
                opening_hours="11:00-22:00",
            ),
            PointOfInterest(
                name=f"{location} Castle",
                category="attraction",
                description="Historic medieval castle with panoramic views",
                address=f"Castle Hill, {location}",
                rating=4.8,
                distance_km=1.2,
                opening_hours="09:00-17:00",
            ),
            PointOfInterest(
                name="Bike Fix Pro",
                category="bike_shop",
                description="Full-service bike shop with quick repairs",
                address=f"78 Gear Lane, {location}",
                rating=4.7,
                distance_km=0.8,
                opening_hours="08:00-19:00",
            ),
            PointOfInterest(
                name="Riverside Restaurant",
                category="restaurant",
                description="Scenic dining by the river, fresh local ingredients",
                address=f"River Walk 5, {location}",
                rating=4.5,
                distance_km=1.5,
                opening_hours="12:00-23:00",
            ),
            PointOfInterest(
                name="Energy Stop",
                category="cafe",
                description="Quick service cafe with energy snacks and smoothies",
                address=f"22 Sprint Avenue, {location}",
                rating=4.2,
                distance_km=0.2,
                opening_hours="06:00-20:00",
            ),
            PointOfInterest(
                name=f"{location} Museum",
                category="attraction",
                description="Local history and cultural exhibits",
                address=f"Museum Plaza 1, {location}",
                rating=4.3,
                distance_km=0.6,
                opening_hours="10:00-18:00",
            ),
            PointOfInterest(
                name="Wheel & Spoke",
                category="bike_shop",
                description="Bike rentals and accessories",
                address=f"99 Cycle Road, {location}",
                rating=4.1,
                distance_km=1.0,
                opening_hours="09:00-18:00",
            ),
        ]

        # Filter by categories and radius
        filtered = [
            poi
            for poi in all_pois
            if poi.category in categories and poi.distance_km <= input_data.radius_km
        ]

        # Sort by rating
        filtered.sort(key=lambda p: p.rating, reverse=True)

        return POIOutput(
            location=location,
            points_of_interest=filtered,
        )


# Register the tool
registry.register(GetPointsOfInterestTool())
