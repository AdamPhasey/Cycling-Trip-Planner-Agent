from src.tools.base import BaseTool, registry
from src.models.tools import VisaInput, VisaOutput, CountryVisaInfo


class CheckVisaRequirementsTool(BaseTool):
    """Tool for checking visa requirements."""

    name = "check_visa_requirements"
    description = (
        "Check visa requirements for traveling between countries. Returns "
        "whether a visa is needed, visa type, and maximum stay duration. "
        "Important for planning international cycling trips."
    )
    input_model = VisaInput
    output_model = VisaOutput

    def execute(self, input_data: VisaInput) -> VisaOutput:
        """Return mock visa data."""
        nationality = input_data.nationality.lower()
        destinations = input_data.destination_countries

        # Mock visa database (simplified)
        # EU/Schengen area and common nationalities
        schengen_countries = {
            "germany", "france", "italy", "spain", "netherlands",
            "belgium", "austria", "switzerland", "portugal", "poland",
            "czech republic", "denmark", "sweden", "norway", "finland",
        }
        eu_nationalities = {
            "german", "french", "italian", "spanish", "dutch",
            "belgian", "austrian", "swiss", "portuguese", "polish",
            "british", "irish", "american", "canadian", "australian",
        }

        countries = []
        for dest in destinations:
            dest_lower = dest.lower()
            is_schengen = dest_lower in schengen_countries
            is_eu_national = nationality in eu_nationalities

            if is_eu_national and is_schengen:
                countries.append(
                    CountryVisaInfo(
                        country=dest,
                        visa_required=False,
                        visa_type=None,
                        max_stay_days=90,
                        notes="Freedom of movement within Schengen area",
                    )
                )
            elif nationality in ["american", "canadian", "australian", "british"] and is_schengen:
                countries.append(
                    CountryVisaInfo(
                        country=dest,
                        visa_required=False,
                        visa_type="tourist",
                        max_stay_days=90,
                        notes="Visa-free for tourism, 90 days within 180-day period",
                    )
                )
            else:
                countries.append(
                    CountryVisaInfo(
                        country=dest,
                        visa_required=True,
                        visa_type="tourist",
                        max_stay_days=30,
                        notes="Tourist visa required, apply at embassy",
                    )
                )

        return VisaOutput(
            nationality=input_data.nationality,
            countries=countries,
        )


# Register the tool
registry.register(CheckVisaRequirementsTool())
