"""
Agent service for Code2KG using DeepAgents with MCP tools
Integrates AWS Bedrock, Neo4j MCP, and S3 MCP for agent-driven code analysis
"""
import os
from typing import Dict, List, Optional
from langchain_aws import ChatBedrockConverse
from langchain_mcp_adapters import MultiServerMCPClient
from deepagents import create_deep_agent
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class AgentService:
    """Service for managing DeepAgents with MCP tools"""

    def __init__(self):
        self.model = None
        self.mcp_client = None
        self.agent = None
        self._initialize()

    def _initialize(self):
        """Initialize Bedrock model and MCP clients"""
        try:
            # Initialize AWS Bedrock with Claude Sonnet 4.5
            logger.info(f"Initializing Bedrock model: {settings.BEDROCK_MODEL_ID}")
            self.model = ChatBedrockConverse(
                model=settings.BEDROCK_MODEL_ID,
                region_name=settings.BEDROCK_REGION,
                temperature=0.1,
                max_tokens=4096
            )

            # Initialize MCP clients for Neo4j and S3
            logger.info("Initializing MCP clients")
            self._setup_mcp_clients()

            # Create DeepAgent with MCP tools
            logger.info("Creating DeepAgent")
            self._create_agent()

        except Exception as e:
            logger.error(f"Failed to initialize AgentService: {str(e)}")
            raise

    def _setup_mcp_clients(self):
        """Set up MCP clients for Neo4j and S3"""
        mcp_servers = {
            "neo4j": {
                "command": "mcp-neo4j-cypher",
                "env": {
                    "NEO4J_URI": settings.NEO4J_URI,
                    "NEO4J_USER": settings.NEO4J_USER,
                    "NEO4J_PASSWORD": settings.NEO4J_PASSWORD
                }
            },
            # S3 MCP will be configured when AWS releases official Python package
            # For now, we'll use boto3 directly in tools
        }

        try:
            self.mcp_client = MultiServerMCPClient(mcp_servers)
            logger.info("MCP clients initialized successfully")
        except Exception as e:
            logger.warning(f"MCP client setup failed (this is OK for MVP): {str(e)}")
            self.mcp_client = None

    def _create_agent(self):
        """Create DeepAgent with custom tools and MCP integration"""
        try:
            # Get MCP tools if available
            mcp_tools = []
            if self.mcp_client:
                try:
                    mcp_tools = self.mcp_client.get_tools()
                    logger.info(f"Loaded {len(mcp_tools)} MCP tools")
                except Exception as e:
                    logger.warning(f"Could not load MCP tools: {str(e)}")

            # Create custom tools for code analysis
            custom_tools = self._create_custom_tools()

            # Combine all tools
            all_tools = mcp_tools + custom_tools

            # Create DeepAgent
            self.agent = create_deep_agent(
                model=self.model,
                tools=all_tools,
                system_prompt=self._get_system_prompt()
            )

            logger.info("DeepAgent created successfully")

        except Exception as e:
            logger.error(f"Failed to create agent: {str(e)}")
            raise

    def _create_custom_tools(self) -> List:
        """Create custom tools for code analysis"""
        from langchain.tools import tool

        @tool
        def get_repository_info(repo_id: str) -> Dict:
            """Get basic information about a repository"""
            # This would query metadata from database
            return {
                "repo_id": repo_id,
                "status": "available"
            }

        @tool
        def read_file_from_s3(repo_id: str, file_path: str) -> str:
            """Read a specific file from S3 storage"""
            # Implementation using boto3
            import boto3
            s3 = boto3.client('s3', region_name=settings.AWS_REGION)

            try:
                # Download file from S3
                obj_key = f"repositories/{repo_id}/{file_path}"
                response = s3.get_object(
                    Bucket=settings.S3_BUCKET_NAME,
                    Key=obj_key
                )
                content = response['Body'].read().decode('utf-8')
                return content
            except Exception as e:
                return f"Error reading file: {str(e)}"

        @tool
        def list_repository_files(repo_id: str, prefix: str = "") -> List[str]:
            """List all files in a repository from S3"""
            import boto3
            s3 = boto3.client('s3', region_name=settings.AWS_REGION)

            try:
                obj_prefix = f"repositories/{repo_id}/{prefix}"
                response = s3.list_objects_v2(
                    Bucket=settings.S3_BUCKET_NAME,
                    Prefix=obj_prefix
                )

                files = []
                for obj in response.get('Contents', []):
                    file_path = obj['Key'].replace(f"repositories/{repo_id}/", "")
                    files.append(file_path)

                return files
            except Exception as e:
                return [f"Error listing files: {str(e)}"]

        return [get_repository_info, read_file_from_s3, list_repository_files]

    def _get_system_prompt(self) -> str:
        """Get system prompt for the agent"""
        return """You are a code analysis expert specializing in building knowledge graphs from code repositories.

Your capabilities:
1. Read and analyze code files from S3 storage
2. Extract code relationships (imports, function calls, class inheritance)
3. Build and query Neo4j knowledge graphs using Cypher
4. Provide insights about code structure, dependencies, and patterns

When analyzing code:
- Start by understanding the repository structure
- Identify key files and their relationships
- Extract functions, classes, and their connections
- Build a comprehensive knowledge graph in Neo4j
- Provide clear explanations of your findings

Always use the available tools to:
- Read files from S3 when you need to see code content
- Query and update the Neo4j graph for storing relationships
- Break down complex analysis into smaller tasks using subagents when needed

Be thorough, accurate, and explain your reasoning."""

    async def analyze_repository(
        self,
        repo_id: str,
        query: Optional[str] = None
    ) -> Dict:
        """
        Use DeepAgent to analyze a repository and build/enhance the knowledge graph

        Args:
            repo_id: Repository identifier
            query: Optional specific query from user

        Returns:
            Analysis results
        """
        try:
            if query is None:
                query = f"""Analyze the repository with ID: {repo_id}

Please:
1. List all files in the repository
2. Identify the main programming languages used
3. Extract key functions and classes
4. Build a knowledge graph in Neo4j with:
   - File nodes
   - Function/Class nodes
   - Import relationships
   - Call relationships (if possible to infer)
5. Provide a summary of the repository structure

Use the available tools to accomplish this."""

            # Invoke the agent
            logger.info(f"Invoking DeepAgent for repo {repo_id}")

            if self.agent:
                result = await self.agent.ainvoke({
                    "messages": [{"role": "user", "content": query}]
                })

                return {
                    "repo_id": repo_id,
                    "status": "completed",
                    "result": result
                }
            else:
                return {
                    "repo_id": repo_id,
                    "status": "error",
                    "message": "Agent not initialized"
                }

        except Exception as e:
            logger.error(f"Failed to analyze repository: {str(e)}")
            return {
                "repo_id": repo_id,
                "status": "error",
                "message": str(e)
            }

    async def query_knowledge_graph(
        self,
        repo_id: str,
        user_query: str
    ) -> Dict:
        """
        Use DeepAgent to answer questions about the code knowledge graph

        Args:
            repo_id: Repository identifier
            user_query: Natural language question from user

        Returns:
            Query results
        """
        try:
            enhanced_query = f"""For repository {repo_id}:

User question: {user_query}

Please:
1. Use Neo4j MCP tools to query the knowledge graph
2. Provide a clear, detailed answer based on the graph data
3. Include relevant code examples if applicable
4. Explain the relationships you found

Use Cypher queries through the Neo4j MCP tools to get accurate data."""

            if self.agent:
                result = await self.agent.ainvoke({
                    "messages": [{"role": "user", "content": enhanced_query}]
                })

                return {
                    "repo_id": repo_id,
                    "query": user_query,
                    "status": "completed",
                    "result": result
                }
            else:
                return {
                    "repo_id": repo_id,
                    "status": "error",
                    "message": "Agent not initialized"
                }

        except Exception as e:
            logger.error(f"Failed to query knowledge graph: {str(e)}")
            return {
                "repo_id": repo_id,
                "status": "error",
                "message": str(e)
            }
