import pytest
from datetime import date
from src.tools.accommodation import FindAccommodationTool
from src.models.tools import AccommodationInput, AccommodationOutput


class TestFindAccommodationTool:
    def setup_method(self):
        self.tool = FindAccommodationTool()

    def test_tool_metadata(self):
        """Test tool has correct metadata."""
        assert self.tool.name == "find_accommodation"
        assert "accommodation" in self.tool.description.lower()

    def test_get_schema(self):
        """Test schema generation."""
        schema = self.tool.get_schema()
        assert schema["name"] == "find_accommodation"
        assert "input_schema" in schema

    def test_execute_basic_search(self):
        """Test basic accommodation search."""
        input_data = AccommodationInput(
            location="Dresden",
            check_in_date=date(2024, 6, 15),
            check_out_date=date(2024, 6, 16),
        )
        result = self.tool.execute(input_data)

        assert isinstance(result, AccommodationOutput)
        assert result.location == "Dresden"
        assert len(result.listings) > 0
        assert result.total_found > 0

    def test_filter_by_type(self):
        """Test filtering by accommodation type."""
        input_data = AccommodationInput(
            location="Dresden",
            check_in_date=date(2024, 6, 15),
            check_out_date=date(2024, 6, 16),
            accommodation_type="hostel",
        )
        result = self.tool.execute(input_data)

        for listing in result.listings:
            assert listing.type == "hostel"

    def test_filter_by_price(self):
        """Test filtering by max price."""
        input_data = AccommodationInput(
            location="Dresden",
            check_in_date=date(2024, 6, 15),
            check_out_date=date(2024, 6, 16),
            max_price_per_night=40,
        )
        result = self.tool.execute(input_data)

        for listing in result.listings:
            assert listing.price_per_night <= 40

    def test_listing_has_required_fields(self):
        """Test that listings have all required fields."""
        input_data = AccommodationInput(
            location="Dresden",
            check_in_date=date(2024, 6, 15),
            check_out_date=date(2024, 6, 16),
        )
        result = self.tool.execute(input_data)

        for listing in result.listings:
            assert listing.name
            assert listing.type in ["camping", "hostel", "hotel"]
            assert listing.address
            assert listing.price_per_night >= 0
            assert 0 <= listing.rating <= 5
            assert isinstance(listing.has_bike_storage, bool)
            assert isinstance(listing.amenities, list)
