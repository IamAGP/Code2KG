import boto3
import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class S3Service:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME

    async def upload_repository(self, local_path: str, repo_id: str) -> str:
        """
        Zip and upload a repository to S3

        Args:
            local_path: Path to the local repository
            repo_id: Unique identifier for the repository

        Returns:
            S3 key where the repo was uploaded
        """
        try:
            # Create a temporary zip file
            with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_file:
                zip_path = tmp_file.name

            # Zip the repository
            shutil.make_archive(
                zip_path.replace('.zip', ''),
                'zip',
                local_path
            )

            # Upload to S3
            s3_key = f"repositories/{repo_id}/repo.zip"
            self.s3_client.upload_file(
                zip_path,
                self.bucket_name,
                s3_key
            )

            # Cleanup temp zip
            os.remove(zip_path)

            logger.info(f"Uploaded repository {repo_id} to S3: {s3_key}")
            return s3_key

        except Exception as e:
            logger.error(f"Failed to upload repository {repo_id}: {str(e)}")
            raise

    async def download_repository(self, repo_id: str, local_path: Optional[str] = None) -> str:
        """
        Download and extract a repository from S3

        Args:
            repo_id: Unique identifier for the repository
            local_path: Where to extract the repo (defaults to temp_repos)

        Returns:
            Path to extracted repository
        """
        try:
            s3_key = f"repositories/{repo_id}/repo.zip"

            # Create download directory
            if local_path is None:
                local_path = os.path.join(settings.TEMP_REPO_DIR, repo_id)

            os.makedirs(local_path, exist_ok=True)

            # Download zip
            zip_path = os.path.join(local_path, "repo.zip")
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                zip_path
            )

            # Extract
            shutil.unpack_archive(zip_path, local_path)

            # Remove zip
            os.remove(zip_path)

            logger.info(f"Downloaded repository {repo_id} from S3 to {local_path}")
            return local_path

        except Exception as e:
            logger.error(f"Failed to download repository {repo_id}: {str(e)}")
            raise

    async def delete_repository(self, repo_id: str):
        """Delete a repository from S3"""
        try:
            s3_key = f"repositories/{repo_id}/repo.zip"
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            logger.info(f"Deleted repository {repo_id} from S3")
        except Exception as e:
            logger.error(f"Failed to delete repository {repo_id}: {str(e)}")
            raise

    def repository_exists(self, repo_id: str) -> bool:
        """Check if a repository exists in S3"""
        try:
            s3_key = f"repositories/{repo_id}/repo.zip"
            self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            return True
        except:
            return False
