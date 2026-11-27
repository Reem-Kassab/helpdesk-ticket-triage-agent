
from app.database.connection import get_connection


def create_tables():
    """Create all database tables if they do not exist."""

    schema = """
    CREATE TABLE IF NOT EXISTS teams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_name TEXT NOT NULL UNIQUE,
        responsibility TEXT NOT NULL,
        contact_email TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        service_name TEXT NOT NULL UNIQUE,
        description TEXT NOT NULL,
        criticality TEXT NOT NULL
            CHECK (criticality IN ('Low', 'Medium', 'High', 'Critical')),
        owner_team_id INTEGER NOT NULL,
        FOREIGN KEY (owner_team_id)
            REFERENCES teams(id)
    );

    CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_code TEXT NOT NULL UNIQUE,
        service_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        root_cause TEXT NOT NULL,
        resolution TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (service_id)
            REFERENCES services(id)
    );

    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        description TEXT NOT NULL,
        employee_id TEXT NOT NULL,

        category TEXT,
        priority TEXT CHECK (
            priority IS NULL OR
            priority IN ('Low', 'Medium', 'High', 'Critical')
        ),

        affected_service_id INTEGER,
        assigned_team_id INTEGER,

        reason TEXT,
        recommended_action TEXT,

        needs_human_review INTEGER NOT NULL DEFAULT 0
            CHECK (needs_human_review IN (0, 1)),

        confidence REAL CHECK (
            confidence IS NULL OR
            (confidence >= 0 AND confidence <= 1)
        ),

        status TEXT NOT NULL DEFAULT 'New'
            CHECK (status IN ('New', 'In Progress', 'Resolved', 'Closed')),

        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY (affected_service_id)
            REFERENCES services(id),

        FOREIGN KEY (assigned_team_id)
            REFERENCES teams(id)
    );

    CREATE INDEX IF NOT EXISTS idx_incidents_service_id
    ON incidents(service_id);

    CREATE INDEX IF NOT EXISTS idx_tickets_priority
    ON tickets(priority);

    CREATE INDEX IF NOT EXISTS idx_tickets_status
    ON tickets(status);
    """

    with get_connection() as connection:
        connection.executescript(schema)

    print("Database tables created successfully.")


if __name__ == "__main__":
    create_tables()
