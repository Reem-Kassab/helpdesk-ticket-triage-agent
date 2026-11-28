
from app.database.models import get_service_info as fetch_service_info


def lookup_service(service_name: str) -> dict | None:
    """
    Retrieve service information and its responsible team.

    Args:
        service_name: Name of the service to look up.

    Returns:
        Service information including criticality and owner team,
        or None if the service does not exist.
    """

    service_name = service_name.strip()

    if not service_name:
        raise ValueError("Service name cannot be empty.")

    result = fetch_service_info(service_name)

    return result
