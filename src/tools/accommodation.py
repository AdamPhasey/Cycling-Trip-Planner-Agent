from src.tools.base import BaseTool, registry
from src.models.tools import (
    AccommodationInput,
    AccommodationOutput,
    AccommodationListing,
)


class FindAccommodationTool(BaseTool):
    """Tool for finding cycling-friendly accommodation."""

    name = "find_accommodation"
    description = (
        "Find accommodation options at a specific location. Returns a list of "
        "hotels, hostels, or camping sites with prices, ratings, and amenities. "
        "Useful for planning overnight stays during multi-day cycling trips."
    )
    input_model = AccommodationInput
    output_model = AccommodationOutput

    def execute(self, input_data: AccommodationInput) -> AccommodationOutput:
        """Return mock accommodation data."""
        location = input_data.location
        acc_type = input_data.accommodation_type
        max_price = input_data.max_price_per_night
        needs_bike_storage = input_data.bike_storage_required

        # Generate mock listings based on preferences
        all_listings = [
            AccommodationListing(
                name=f"Cyclist's Haven Hostel - {location}",
                type="hostel",
                address=f"123 Bike Lane, {location}",
                price_per_night=35.0,
                rating=4.5,
                has_bike_storage=True,
                amenities=["wifi", "breakfast", "bike_repair_station", "laundry"],
                distance_from_center_km=0.5,
            ),
            AccommodationListing(
                name=f"Budget Inn {location}",
                type="hotel",
                address=f"45 Main Street, {location}",
                price_per_night=65.0,
                rating=3.8,
                has_bike_storage=True,
                amenities=["wifi", "parking", "restaurant"],
                distance_from_center_km=0.3,
            ),
            AccommodationListing(
                name=f"Riverside Camping {location}",
                type="camping",
                address=f"Riverside Park, {location}",
                price_per_night=15.0,
                rating=4.2,
                has_bike_storage=False,
                amenities=["showers", "toilets", "picnic_area"],
                distance_from_center_km=2.0,
            ),
            AccommodationListing(
                name=f"Grand Hotel {location}",
                type="hotel",
                address=f"1 Plaza Central, {location}",
                price_per_night=120.0,
                rating=4.7,
                has_bike_storage=True,
                amenities=["wifi", "spa", "restaurant", "pool", "concierge"],
                distance_from_center_km=0.1,
            ),
            AccommodationListing(
                name=f"Backpacker's Rest {location}",
                type="hostel",
                address=f"78 Adventure Road, {location}",
                price_per_night=25.0,
                rating=4.0,
                has_bike_storage=True,
                amenities=["wifi", "kitchen", "common_room"],
                distance_from_center_km=0.8,
            ),
            AccommodationListing(
                name=f"Forest Edge Campground",
                type="camping",
                address=f"Forest Road 12, near {location}",
                price_per_night=12.0,
                rating=4.4,
                has_bike_storage=False,
                amenities=["fire_pits", "nature_trails", "basic_toilets"],
                distance_from_center_km=5.0,
            ),
        ]

        # Filter based on preferences
        filtered = all_listings

        if acc_type != "any":
            filtered = [l for l in filtered if l.type == acc_type]

        if max_price is not None:
            filtered = [l for l in filtered if l.price_per_night <= max_price]

        if needs_bike_storage:
            # Prioritize but don't exclude
            filtered.sort(key=lambda l: (not l.has_bike_storage, l.price_per_night))

        return AccommodationOutput(
            location=location,
            listings=filtered[:5],  # Return top 5
            total_found=len(filtered),
        )


# Register the tool
registry.register(FindAccommodationTool())
