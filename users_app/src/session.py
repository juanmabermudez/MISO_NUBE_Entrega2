from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os


class DatabaseConfig:
    """
    This class handles the configuration for the database connection.
    """

    def __init__(self):
        required_env_vars = ['DB_USER', 'DB_PASSWORD', 'DB_HOST', 'DB_PORT', 'DB_NAME']
        for var in required_env_vars:
            if not os.environ.get(var):
                raise EnvironmentError(f"Required environment variable '{var}' is not set")

    def get_database_url(self):
        """
        Constructs and returns the database connection URL using environment variables.
        """
        db_user = os.environ['DB_USER']
        db_pass = os.environ['DB_PASSWORD']
        db_host = os.environ['DB_HOST']
        db_port = os.environ['DB_PORT']
        db_name = os.environ['DB_NAME']

        return f'postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}'


db_config = DatabaseConfig()
engine = create_engine(db_config.get_database_url())
Session = sessionmaker(bind=engine)
