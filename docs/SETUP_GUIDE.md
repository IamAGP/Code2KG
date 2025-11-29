# Code2KG Setup Guide

## MCP-Native Architecture

Code2KG uses a cutting-edge **Model Context Protocol (MCP) native architecture** with DeepAgents for intelligent code analysis.

### Architecture Overview

```
User Input (Git URL)
    ↓
FastAPI Backend
    ├── Clone Repo (GitPython)
    ├── Parse Code (Tree-sitter) → Basic structure
    ├── Upload to S3 → Archive
    └── Cleanup Temp → No disk pollution
         ↓
DeepAgent (AWS Bedrock Sonnet 4.5)
    ├── Read files via S3 MCP
    ├── Build KG via Neo4j MCP
    ├── Semantic analysis
    └── Query answering
         ↓
Neo4j Knowledge Graph
```

## Prerequisites

### 1. AWS Account Setup

You need:
- **AWS Account** with active credentials
- **S3 Bucket**: `Code2KG` (or customize in `.env`)
- **Bedrock Access**: Enable Claude Sonnet 4.5 in your region
- **IAM Role/Permissions**:
  - `s3:GetObject`, `s3:PutObject`, `s3:ListBucket`
  - `bedrock:InvokeModel`

### 2. Neo4j Database

Choose one:
- **Neo4j Desktop** (local development)
- **Neo4j Aura** (cloud, free tier available)
- **Docker**: `docker run -p 7687:7687 -p 7474:7474 neo4j:latest`

### 3. System Requirements

- **Python**: 3.10+
- **Node.js**: 18+ (for frontend)
- **Git**: Latest version
- **AWS CLI**: Configured with credentials

## Installation Steps

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your settings:
   ```env
   # Neo4j
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_neo4j_password

   # AWS
   AWS_REGION=us-east-1
   S3_BUCKET_NAME=Code2KG

   # Bedrock
   BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-5-20250929-v1:0
   BEDROCK_REGION=us-east-1
   ```

5. **Configure AWS credentials**
   ```bash
   aws configure
   # Enter your AWS Access Key ID
   # Enter your AWS Secret Access Key
   # Enter your default region: us-east-1
   ```

6. **Create S3 bucket** (if not exists)
   ```bash
   aws s3 mb s3://Code2KG --region us-east-1
   ```

7. **Start the backend**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

   API will be available at:
   - **API**: http://localhost:8000
   - **Docs**: http://localhost:8000/docs
   - **Health**: http://localhost:8000/health

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env.local
   ```

   Edit `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

   Frontend will be available at: http://localhost:3000

## Testing the Setup

### 1. Test Backend Health

```bash
curl http://localhost:8000/health
# Should return: {"status":"healthy"}
```

### 2. Test Repository Analysis

Via UI:
1. Open http://localhost:3000
2. Enter a Git URL (e.g., `https://github.com/yourusername/small-repo.git`)
3. Click "Add Repository"
4. Watch the status change: `queued → cloning → parsing → uploading → analyzing → completed`

Via API:
```bash
curl -X POST http://localhost:8000/api/repositories \
  -H "Content-Type: application/json" \
  -d '{
    "git_url": "https://github.com/yourusername/small-repo.git",
    "branch": "main"
  }'
```

### 3. Query the Knowledge Graph

Once status is `completed`:
```bash
curl -X POST "http://localhost:8000/api/repositories/{repo-id}/query?query=What%20functions%20are%20defined%20in%20this%20repo"
```

## MCP Server Configuration

### Neo4j MCP Server

The backend automatically configures the Neo4j MCP server using environment variables:
- `NEO4J_URI`
- `NEO4J_USER`
- `NEO4J_PASSWORD`

DeepAgents access Neo4j through MCP tools:
- Schema extraction
- Cypher query generation
- Graph updates
- Relationship queries

### S3 MCP Server

Currently using boto3 directly (AWS S3 MCP Python package coming soon).

Custom tools are provided for:
- `read_file_from_s3(repo_id, file_path)` - Read specific files
- `list_repository_files(repo_id, prefix)` - List files in S3

## Architecture Details

### Workflow: Adding a Repository

```
POST /api/repositories
    ↓
1. Clone repository to temp_repos/{repo-id}
2. Tree-sitter parsing → Extract functions, classes, imports
3. Zip and upload to S3: s3://Code2KG/repositories/{repo-id}/repo.zip
4. Delete temp folder → Clean disk
5. Trigger DeepAgent:
   - Agent reads file list from S3
   - Agent analyzes code structure
   - Agent builds Neo4j knowledge graph via MCP
   - Agent stores relationships
    ↓
Status: completed
```

### Workflow: Querying the Graph

```
POST /api/repositories/{id}/query?query=...
    ↓
DeepAgent receives query
    ↓
1. Agent understands natural language query
2. Agent determines what data is needed
3. Agent uses Neo4j MCP to generate Cypher
4. Agent executes Cypher query
5. Agent reads relevant files from S3 (if needed)
6. Agent synthesizes answer
    ↓
Return structured result
```

## Troubleshooting

### AWS Bedrock Access Denied

```
Error: Access Denied to Bedrock model
```

**Solution**:
1. Go to AWS Bedrock console
2. Navigate to "Model access"
3. Request access to Anthropic Claude models
4. Wait for approval (usually instant)

### Neo4j Connection Failed

```
Error: Failed to connect to Neo4j
```

**Solution**:
1. Check Neo4j is running: visit http://localhost:7474
2. Verify credentials in `.env`
3. Check URI format: `bolt://localhost:7687`

### S3 Bucket Not Found

```
Error: Bucket 'Code2KG' does not exist
```

**Solution**:
```bash
aws s3 mb s3://Code2KG --region us-east-1
```

### MCP Tools Not Loading

```
Warning: Could not load MCP tools
```

**Solution**: This is OK for MVP! The system will work with basic boto3 and direct Neo4j connections. MCP enhances but isn't required initially.

## Advanced Configuration

### Using Different Bedrock Model

Edit `.env`:
```env
# For global profile (10% cheaper)
BEDROCK_MODEL_ID=global.anthropic.claude-sonnet-4-5-20250929-v1:0

# For EU residency
BEDROCK_MODEL_ID=eu.anthropic.claude-sonnet-4-5-20250929-v1:0
```

### Custom S3 Bucket

```env
S3_BUCKET_NAME=my-custom-bucket-name
```

### Deploying to Production

See `docs/DEPLOYMENT.md` for:
- Docker containerization
- Railway/Fly.io deployment
- Kubernetes setup
- Environment variable management

## Next Steps

1. **Add more languages**: Extend `parser_service.py` to support Java, Go, etc.
2. **Enhanced agents**: Create specialized subagents for security analysis, performance optimization
3. **Real-time updates**: Add webhook support for automatic re-analysis on git push
4. **UI improvements**: Add interactive graph visualization with D3.js
5. **Caching**: Implement Redis for faster repeat queries

## Support

- **Documentation**: See `/docs` folder
- **Research**: See `docs/Code2KG_Research_Analysis_2025.md`
- **Issues**: Open GitHub issues for bugs/features
- **API Docs**: http://localhost:8000/docs (when running)
