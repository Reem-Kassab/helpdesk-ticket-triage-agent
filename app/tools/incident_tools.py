
from app.database.models import search_known_incidents


def search_incidents(
    keyword: str,
    service_name: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """
    Search historical incidents using a keyword.

    Args:
        keyword: The problem description or search keyword.
        service_name: Optional service name to narrow the search.
        limit: Maximum number of incidents to return.

    Returns:
        A list of matching historical incidents.
    """

    keyword = keyword.strip()

    if not keyword:
        raise ValueError("Search keyword cannot be empty.")

    if limit < 1 or limit > 20:
        raise ValueError("Limit must be between 1 and 20.")

    results = search_known_incidents(
        keyword=keyword,
        service_name=service_name,
        limit=limit,
    )

    return results
