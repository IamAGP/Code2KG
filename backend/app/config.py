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

    # AWS Settings
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "Code2KG"
    AWS_PROFILE: Optional[str] = None

    # AWS Bedrock Settings
    BEDROCK_MODEL_ID: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    BEDROCK_REGION: str = "us-east-1"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
