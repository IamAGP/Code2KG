from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Neo4j Configuration
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"

    # Application Settings
    APP_NAME: str = "Code2KG"
    DEBUG: bool = True

    # Repository Settings
    TEMP_REPO_DIR: str = "./temp_repos"
    MAX_REPO_SIZE_MB: int = 500

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
