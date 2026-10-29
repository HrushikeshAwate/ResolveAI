from sqlalchemy import text

from app.db.session import engine


def get_database_name() -> str:
    """Manual diagnostic that is safe to import during test collection."""
    query = "SELECT current_database()" if engine.dialect.name == "postgresql" else "SELECT 'sqlite'"
    with engine.connect() as connection:
        return str(connection.execute(text(query)).scalar())


if __name__ == "__main__":
    print(get_database_name())
