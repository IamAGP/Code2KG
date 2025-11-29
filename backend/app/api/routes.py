from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime
import uuid
import logging

from app.services.repo_service import RepositoryService
from app.services.parser_service import CodeParser
from app.services.s3_service import S3Service
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services
repo_service = RepositoryService()
parser_service = CodeParser()
s3_service = S3Service()
agent_service = AgentService()

# In-memory storage for MVP (replace with database later)
repositories_db = {}

class RepositoryInput(BaseModel):
    git_url: HttpUrl
    name: Optional[str] = None
    branch: str = "main"

class RepositoryResponse(BaseModel):
    id: str
    name: str
    git_url: str
    status: str
    created_at: str

class GraphStatsResponse(BaseModel):
    nodes: int
    relationships: int
    languages: List[str]

async def process_repository_workflow(repo_id: str, git_url: str, branch: str):
    """
    Background task to process repository:
    1. Clone repo
    2. Parse with Tree-sitter
    3. Upload to S3
    4. Cleanup temp
    5. Trigger DeepAgent for KG building
    """
    try:
        logger.info(f"Starting workflow for repo {repo_id}")

        # Update status
        repositories_db[repo_id]["status"] = "cloning"

        # Step 1: Clone repository
        repo_id_actual, local_path = await repo_service.clone_repository(
            git_url, branch, repo_id
        )

        # Step 2: Parse with Tree-sitter
        repositories_db[repo_id]["status"] = "parsing"
        parsed_data = await parser_service.parse_repository(local_path)

        # Get repository stats
        stats = await repo_service.get_repository_stats(local_path)
        repositories_db[repo_id]["stats"] = stats

        # Step 3: Upload to S3
        repositories_db[repo_id]["status"] = "uploading"
        s3_key = await s3_service.upload_repository(local_path, repo_id)
        repositories_db[repo_id]["s3_key"] = s3_key

        # Step 4: Cleanup temp
        await repo_service.cleanup_local_repository(repo_id)
        logger.info(f"Cleaned up temp files for repo {repo_id}")

        # Step 5: Trigger DeepAgent for KG building
        repositories_db[repo_id]["status"] = "analyzing"
        agent_result = await agent_service.analyze_repository(repo_id)

        repositories_db[repo_id]["status"] = "completed"
        repositories_db[repo_id]["agent_result"] = agent_result

        logger.info(f"Workflow completed for repo {repo_id}")

    except Exception as e:
        logger.error(f"Workflow failed for repo {repo_id}: {str(e)}")
        repositories_db[repo_id]["status"] = "failed"
        repositories_db[repo_id]["error"] = str(e)


@router.post("/repositories", response_model=RepositoryResponse)
async def create_repository(repo: RepositoryInput, background_tasks: BackgroundTasks):
    """
    Analyze a repository from Git URL and create knowledge graph

    Workflow:
    1. Clone repository to temp
    2. Parse code with Tree-sitter
    3. Upload to S3
    4. Cleanup temp
    5. DeepAgent builds knowledge graph in Neo4j
    """
    try:
        # Generate repo ID
        repo_id = str(uuid.uuid4())

        # Extract repo name from URL
        repo_name = repo.name or str(repo.git_url).rstrip('/').split('/')[-1].replace('.git', '')

        # Store in database
        repositories_db[repo_id] = {
            "id": repo_id,
            "name": repo_name,
            "git_url": str(repo.git_url),
            "branch": repo.branch,
            "status": "queued",
            "created_at": datetime.utcnow().isoformat()
        }

        # Start background processing
        background_tasks.add_task(
            process_repository_workflow,
            repo_id,
            str(repo.git_url),
            repo.branch
        )

        return {
            "id": repo_id,
            "name": repo_name,
            "git_url": str(repo.git_url),
            "status": "queued",
            "created_at": repositories_db[repo_id]["created_at"]
        }

    except Exception as e:
        logger.error(f"Failed to create repository: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/repositories", response_model=List[RepositoryResponse])
async def list_repositories():
    """
    List all analyzed repositories
    """
    return [
        {
            "id": repo["id"],
            "name": repo["name"],
            "git_url": repo["git_url"],
            "status": repo["status"],
            "created_at": repo["created_at"]
        }
        for repo in repositories_db.values()
    ]


@router.get("/repositories/{repo_id}", response_model=RepositoryResponse)
async def get_repository(repo_id: str):
    """
    Get repository details
    """
    if repo_id not in repositories_db:
        raise HTTPException(status_code=404, detail="Repository not found")

    repo = repositories_db[repo_id]
    return {
        "id": repo["id"],
        "name": repo["name"],
        "git_url": repo["git_url"],
        "status": repo["status"],
        "created_at": repo["created_at"]
    }


@router.get("/repositories/{repo_id}/graph", response_model=GraphStatsResponse)
async def get_repository_graph(repo_id: str):
    """
    Get knowledge graph statistics for a repository

    This will query the Neo4j graph via DeepAgent/MCP
    """
    if repo_id not in repositories_db:
        raise HTTPException(status_code=404, detail="Repository not found")

    repo = repositories_db[repo_id]

    # Get stats from repository metadata
    stats = repo.get("stats", {})

    return {
        "nodes": stats.get("total_files", 0),
        "relationships": 0,  # Will be populated by Neo4j
        "languages": stats.get("languages", [])
    }


@router.post("/repositories/{repo_id}/query")
async def query_repository(repo_id: str, query: str):
    """
    Query the knowledge graph using natural language

    Uses DeepAgent with Neo4j MCP to:
    1. Understand the natural language query
    2. Generate appropriate Cypher queries
    3. Execute against the knowledge graph
    4. Return formatted results
    """
    if repo_id not in repositories_db:
        raise HTTPException(status_code=404, detail="Repository not found")

    repo = repositories_db[repo_id]

    if repo["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Repository is {repo['status']}, not ready for querying"
        )

    try:
        # Use DeepAgent to process the query
        result = await agent_service.query_knowledge_graph(repo_id, query)

        return {
            "repo_id": repo_id,
            "query": query,
            "result": result
        }

    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
