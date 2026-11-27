
from app.database.connection import get_connection


def get_service_info(service_name: str):
    """Get service details and its owning team."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                services.id,
                services.service_name,
                services.description,
                services.criticality,
                teams.team_name,
                teams.contact_email
            FROM services
            JOIN teams
                ON services.owner_team_id = teams.id
            WHERE services.service_name = ?
            """,
            (service_name,),
        ).fetchone()

    return dict(row) if row else None


def search_known_incidents(
    keyword: str,
    service_name: str | None = None,
    limit: int = 5,
):
    """Search historical incidents by keyword."""

    query = """
        SELECT
            incidents.incident_code,
            incidents.title,
            incidents.description,
            incidents.root_cause,
            incidents.resolution,
            services.service_name
        FROM incidents
        JOIN services
            ON incidents.service_id = services.id
        WHERE (
            incidents.title LIKE ?
            OR incidents.description LIKE ?
            OR incidents.root_cause LIKE ?
        )
    """

    search_term = f"%{keyword}%"
    parameters = [search_term, search_term, search_term]

    if service_name:
        query += " AND services.service_name = ?"
        parameters.append(service_name)

    query += " ORDER BY incidents.id DESC LIMIT ?"
    parameters.append(limit)

    with get_connection() as connection:
        rows = connection.execute(
            query,
            parameters,
        ).fetchall()

    return [dict(row) for row in rows]


def create_ticket(
    subject: str,
    description: str,
    employee_id: str,
    category: str | None = None,
    priority: str | None = None,
    service_name: str | None = None,
    team_name: str | None = None,
    reason: str | None = None,
    recommended_action: str | None = None,
    needs_human_review: bool = False,
    confidence: float | None = None,
):
    """Save a classified ticket and return its database record."""

    with get_connection() as connection:

        service_id = None
        team_id = None

        if service_name:
            service = connection.execute(
                "SELECT id FROM services WHERE service_name = ?",
                (service_name,),
            ).fetchone()

            if service is None:
                raise ValueError(f"Unknown service: {service_name}")

            service_id = service["id"]

        if team_name:
            team = connection.execute(
                "SELECT id FROM teams WHERE team_name = ?",
                (team_name,),
            ).fetchone()

            if team is None:
                raise ValueError(f"Unknown team: {team_name}")

            team_id = team["id"]

        cursor = connection.execute(
            """
            INSERT INTO tickets (
                subject,
                description,
                employee_id,
                category,
                priority,
                affected_service_id,
                assigned_team_id,
                reason,
                recommended_action,
                needs_human_review,
                confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                subject,
                description,
                employee_id,
                category,
                priority,
                service_id,
                team_id,
                reason,
                recommended_action,
                int(needs_human_review),
                confidence,
            ),
        )

        ticket_id = cursor.lastrowid

        row = connection.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()

    return dict(row)


def get_ticket_by_id(ticket_id: int):
    """Retrieve a ticket with its service and team names."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                tickets.*,
                services.service_name,
                teams.team_name
            FROM tickets
            LEFT JOIN services
                ON tickets.affected_service_id = services.id
            LEFT JOIN teams
                ON tickets.assigned_team_id = teams.id
            WHERE tickets.id = ?
            """,
            (ticket_id,),
        ).fetchone()

    return dict(row) if row else None
