import os
import shutil
import uuid
from git import Repo, GitCommandError
from pathlib import Path
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class RepositoryService:
    def __init__(self):
        self.temp_dir = settings.TEMP_REPO_DIR
        os.makedirs(self.temp_dir, exist_ok=True)

    async def clone_repository(
        self,
        git_url: str,
        branch: str = "main",
        repo_id: Optional[str] = None
    ) -> tuple[str, str]:
        """
        Clone a Git repository to temporary storage

        Args:
            git_url: Git repository URL
            branch: Branch to clone (default: main)
            repo_id: Optional repo ID (auto-generated if not provided)

        Returns:
            Tuple of (repo_id, local_path)
        """
        if repo_id is None:
            repo_id = str(uuid.uuid4())

        local_path = os.path.join(self.temp_dir, repo_id)

        try:
            logger.info(f"Cloning repository {git_url} to {local_path}")

            # Clone the repository
            repo = Repo.clone_from(
                git_url,
                local_path,
                branch=branch,
                depth=1  # Shallow clone to save space
            )

            # Get repository name from URL
            repo_name = git_url.rstrip('/').split('/')[-1].replace('.git', '')

            logger.info(f"Successfully cloned {repo_name} (ID: {repo_id})")
            return repo_id, local_path

        except GitCommandError as e:
            logger.error(f"Failed to clone repository {git_url}: {str(e)}")
            # Cleanup on failure
            if os.path.exists(local_path):
                shutil.rmtree(local_path)
            raise ValueError(f"Failed to clone repository: {str(e)}")

    async def cleanup_local_repository(self, repo_id: str):
        """
        Delete local repository from temp storage

        Args:
            repo_id: Repository identifier
        """
        local_path = os.path.join(self.temp_dir, repo_id)

        if os.path.exists(local_path):
            try:
                shutil.rmtree(local_path)
                logger.info(f"Cleaned up local repository {repo_id} at {local_path}")
            except Exception as e:
                logger.error(f"Failed to cleanup repository {repo_id}: {str(e)}")
                raise

    def get_repository_path(self, repo_id: str) -> str:
        """Get the local path for a repository"""
        return os.path.join(self.temp_dir, repo_id)

    def repository_exists_locally(self, repo_id: str) -> bool:
        """Check if repository exists in local temp storage"""
        local_path = self.get_repository_path(repo_id)
        return os.path.exists(local_path) and os.path.isdir(local_path)

    async def get_repository_stats(self, local_path: str) -> dict:
        """
        Get basic statistics about a repository

        Args:
            local_path: Path to the repository

        Returns:
            Dictionary with repository statistics
        """
        stats = {
            "total_files": 0,
            "total_size_mb": 0,
            "file_types": {},
            "languages": set()
        }

        for root, dirs, files in os.walk(local_path):
            # Skip .git directory
            if '.git' in root:
                continue

            for file in files:
                file_path = os.path.join(root, file)
                try:
                    # Count files
                    stats["total_files"] += 1

                    # Calculate size
                    size = os.path.getsize(file_path)
                    stats["total_size_mb"] += size / (1024 * 1024)

                    # Track file extensions
                    ext = Path(file).suffix
                    if ext:
                        stats["file_types"][ext] = stats["file_types"].get(ext, 0) + 1

                        # Detect languages
                        language = self._detect_language(ext)
                        if language:
                            stats["languages"].add(language)

                except Exception as e:
                    logger.warning(f"Could not process file {file_path}: {str(e)}")

        stats["languages"] = list(stats["languages"])
        return stats

    def _detect_language(self, extension: str) -> Optional[str]:
        """Detect programming language from file extension"""
        language_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.tsx': 'TypeScript',
            '.jsx': 'JavaScript',
            '.java': 'Java',
            '.go': 'Go',
            '.rs': 'Rust',
            '.cpp': 'C++',
            '.c': 'C',
            '.h': 'C/C++',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.cs': 'C#',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
        }
        return language_map.get(extension.lower())
