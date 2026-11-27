
from pathlib import Path

import yaml

from app.database.connection import get_connection


BASE_DIR = Path(__file__).resolve().parents[2]
SEED_FILE = BASE_DIR / "data" / "seed_data.yaml"


def load_seed_data():
    """Load initial data from the YAML file."""

    with SEED_FILE.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("Seed file must contain a YAML mapping.")

    for key in ("teams", "services", "incidents"):
        if not isinstance(data.get(key), list):
            raise ValueError(f"Missing or invalid '{key}' section in seed file.")

    return data


def seed_teams(connection, teams):
    """Insert or update teams."""

    for team in teams:
        connection.execute(
            """
            INSERT INTO teams (
                team_name,
                responsibility,
                contact_email
            )
            VALUES (?, ?, ?)
            ON CONFLICT(team_name) DO UPDATE SET
                responsibility = excluded.responsibility,
                contact_email = excluded.contact_email
            """,
            (
                team["team_name"],
                team["responsibility"],
                team["contact_email"],
            ),
        )


def seed_services(connection, services):
    """Insert or update services."""

    for service in services:

        team = connection.execute(
            "SELECT id FROM teams WHERE team_name = ?",
            (service["owner_team"],),
        ).fetchone()

        if team is None:
            raise ValueError(
                f"Unknown owner team: {service['owner_team']}"
            )

        connection.execute(
            """
            INSERT INTO services (
                service_name,
                description,
                criticality,
                owner_team_id
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(service_name) DO UPDATE SET
                description = excluded.description,
                criticality = excluded.criticality,
                owner_team_id = excluded.owner_team_id
            """,
            (
                service["service_name"],
                service["description"],
                service["criticality"],
                team["id"],
            ),
        )


def seed_incidents(connection, incidents):
    """Insert or update historical incidents."""

    for incident in incidents:

        service = connection.execute(
            "SELECT id FROM services WHERE service_name = ?",
            (incident["service_name"],),
        ).fetchone()

        if service is None:
            raise ValueError(
                f"Unknown service: {incident['service_name']}"
            )

        connection.execute(
            """
            INSERT INTO incidents (
                incident_code,
                service_id,
                title,
                description,
                root_cause,
                resolution
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(incident_code) DO UPDATE SET
                service_id = excluded.service_id,
                title = excluded.title,
                description = excluded.description,
                root_cause = excluded.root_cause,
                resolution = excluded.resolution
            """,
            (
                incident["incident_code"],
                service["id"],
                incident["title"],
                incident["description"],
                incident["root_cause"],
                incident["resolution"],
            ),
        )


def seed_database():
    """Load and insert all initial data in one transaction."""

    data = load_seed_data()

    with get_connection() as connection:
        seed_teams(connection, data["teams"])
        seed_services(connection, data["services"])
        seed_incidents(connection, data["incidents"])

    print("Seed data inserted successfully.")


if __name__ == "__main__":
    seed_database()
