from pydantic import BaseModel, Field
from datetime import date


# Route Tool Models
class RouteInput(BaseModel):
    """Input for getting a cycling route."""

    start_location: str = Field(description="Starting point of the route")
    end_location: str = Field(description="Ending point of the route")
    waypoints: list[str] = Field(
        default_factory=list, description="Optional intermediate stops"
    )
    avoid_highways: bool = Field(
        default=True, description="Whether to avoid highways"
    )
    prefer_bike_paths: bool = Field(
        default=True, description="Whether to prefer dedicated bike paths"
    )


class RouteWaypoint(BaseModel):
    """A waypoint on the route."""

    name: str
    latitude: float
    longitude: float
    distance_from_start_km: float
    elevation_m: float


class RouteOutput(BaseModel):
    """Output from the route tool."""

    total_distance_km: float
    estimated_duration_hours: float
    waypoints: list[RouteWaypoint]
    route_type: str  # scenic, direct, bike_path
    difficulty: str  # easy, moderate, challenging


# Accommodation Tool Models
class AccommodationInput(BaseModel):
    """Input for finding accommodation."""

    location: str = Field(description="Location to search for accommodation")
    check_in_date: date = Field(description="Check-in date")
    check_out_date: date = Field(description="Check-out date")
    accommodation_type: str = Field(
        default="any",
        description="Type: camping, hostel, hotel, any",
    )
    max_price_per_night: float | None = Field(
        default=None, description="Maximum price per night"
    )
    bike_storage_required: bool = Field(
        default=True, description="Whether bike storage is needed"
    )


class AccommodationListing(BaseModel):
    """A single accommodation option."""

    name: str
    type: str
    address: str
    price_per_night: float
    rating: float
    has_bike_storage: bool
    amenities: list[str]
    distance_from_center_km: float


class AccommodationOutput(BaseModel):
    """Output from the accommodation tool."""

    location: str
    listings: list[AccommodationListing]
    total_found: int


# Weather Tool Models
class WeatherInput(BaseModel):
    """Input for getting weather forecast."""

    location: str = Field(description="Location for weather forecast")
    start_date: date = Field(description="Start date for forecast")
    end_date: date = Field(description="End date for forecast")


class DailyWeather(BaseModel):
    """Weather for a single day."""

    date: date
    condition: str  # sunny, cloudy, rainy, stormy
    temperature_high_c: float
    temperature_low_c: float
    precipitation_chance: float
    wind_speed_kmh: float
    wind_direction: str
    cycling_rating: str  # excellent, good, fair, poor


class WeatherOutput(BaseModel):
    """Output from the weather tool."""

    location: str
    forecast: list[DailyWeather]


# Elevation Tool Models
class ElevationInput(BaseModel):
    """Input for getting elevation profile."""

    start_location: str = Field(description="Starting point")
    end_location: str = Field(description="Ending point")
    waypoints: list[str] = Field(
        default_factory=list, description="Intermediate points"
    )


class ElevationPoint(BaseModel):
    """Elevation at a point along the route."""

    location: str
    distance_km: float
    elevation_m: float


class ElevationOutput(BaseModel):
    """Output from the elevation tool."""

    profile: list[ElevationPoint]
    total_ascent_m: float
    total_descent_m: float
    max_elevation_m: float
    min_elevation_m: float
    difficulty_rating: str  # flat, rolling, hilly, mountainous


# Points of Interest Tool Models
class POIInput(BaseModel):
    """Input for finding points of interest."""

    location: str = Field(description="Location to search around")
    radius_km: float = Field(default=10, description="Search radius in km")
    categories: list[str] = Field(
        default_factory=lambda: ["restaurant", "cafe", "attraction"],
        description="Categories to search for",
    )


class PointOfInterest(BaseModel):
    """A point of interest."""

    name: str
    category: str
    description: str
    address: str
    rating: float
    distance_km: float
    opening_hours: str | None = None


class POIOutput(BaseModel):
    """Output from the POI tool."""

    location: str
    points_of_interest: list[PointOfInterest]


# Visa Tool Models
class VisaInput(BaseModel):
    """Input for checking visa requirements."""

    nationality: str = Field(description="Traveler's nationality/passport country")
    destination_countries: list[str] = Field(
        description="Countries to be visited"
    )


class CountryVisaInfo(BaseModel):
    """Visa information for a single country."""

    country: str
    visa_required: bool
    visa_type: str | None = None  # tourist, transit, etc.
    max_stay_days: int | None = None
    notes: str | None = None


class VisaOutput(BaseModel):
    """Output from the visa tool."""

    nationality: str
    countries: list[CountryVisaInfo]


# Budget Tool Models
class BudgetInput(BaseModel):
    """Input for estimating trip budget."""

    destination_country: str = Field(description="Country for budget estimation")
    num_days: int = Field(description="Number of days")
    accommodation_type: str = Field(
        default="hostel", description="Type of accommodation"
    )
    meal_preference: str = Field(
        default="mixed",
        description="Meal preference: budget, mixed, restaurant",
    )
    include_activities: bool = Field(
        default=True, description="Include activity costs"
    )


class BudgetBreakdown(BaseModel):
    """Budget breakdown by category."""

    accommodation: float
    food: float
    activities: float
    transportation: float
    miscellaneous: float


class BudgetOutput(BaseModel):
    """Output from the budget tool."""

    destination_country: str
    num_days: int
    currency: str
    daily_budget: BudgetBreakdown
    total_budget: BudgetBreakdown
    budget_level: str  # budget, moderate, comfortable
