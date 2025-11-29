# Code2KG

Transform code repositories into queryable knowledge graphs with natural language interaction.

## Overview

Code2KG is a platform that converts Git repositories into Neo4j knowledge graphs, enabling developers to understand code structure, dependencies, and relationships through an intuitive visual interface and conversational queries.

### Key Features (MVP)

- **MCP-Native Architecture**: Built on Model Context Protocol for seamless tool integration
- **DeepAgents Powered**: Uses LangChain DeepAgents with AWS Bedrock (Claude Sonnet 4.5)
- **Hybrid Parsing**: Tree-sitter for structure + LLM agents for semantic understanding
- **Cloud Storage**: S3-based repository archiving (zero local disk pollution)
- **Knowledge Graph**: Neo4j graph database accessed via MCP tools
- **Natural Language Queries**: Ask questions about code in plain English
- **Repository Management**: Dropdown selector with real-time status tracking
- **RESTful API**: FastAPI backend with OpenAPI documentation

## Architecture

```
Code2KG/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── api/      # API routes
│   │   ├── models/   # Pydantic models
│   │   ├── services/ # Business logic
│   │   └── main.py   # App entry point
│   └── requirements.txt
├── frontend/         # Next.js application
│   ├── app/          # Pages and layouts
│   ├── components/   # React components
│   └── package.json
└── docs/             # Documentation
```

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **AI/Agents**: LangChain DeepAgents + LangGraph
- **LLM**: AWS Bedrock (Claude Sonnet 4.5)
- **MCP Tools**: Neo4j MCP, S3 MCP (via langchain-mcp-adapters)
- **Database**: Neo4j (Graph Database via MCP)
- **Storage**: AWS S3 (Repository archival)
- **Code Parsing**: Tree-sitter (AST) + GitPython
- **API Docs**: OpenAPI/Swagger

### Frontend
- **Framework**: Next.js 14 (React, App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Visualization**: React Force Graph + D3.js (coming soon)

## MCP-Native Workflow

```
User adds Git URL → Backend processes
    ↓
1. Clone repository to temp
2. Parse with Tree-sitter (functions, classes, imports)
3. Upload to S3 → s3://Code2KG/repositories/{id}/repo.zip
4. Delete temp (no disk pollution!)
5. Trigger DeepAgent
    ↓
DeepAgent (Claude Sonnet 4.5 on Bedrock)
    ├── Read files from S3 via MCP tools
    ├── Analyze code semantically
    ├── Build knowledge graph via Neo4j MCP
    └── Store relationships
    ↓
When user queries:
    ├── Agent understands natural language
    ├── Generates Cypher via Neo4j MCP
    ├── Executes query
    └── Returns insights
```

**Key Benefits**:
- ✅ No custom Neo4j code - agents handle everything via MCP
- ✅ No local disk usage - everything archived to S3
- ✅ Agent-driven - LLM does the heavy lifting for semantic analysis
- ✅ Extensible - easy to add new MCP tools and capabilities

## Getting Started

### Prerequisites

- **Python**: 3.10+
- **Node.js**: 18+
- **Neo4j**: 5.x (local/Docker) or Neo4j Aura (free tier)
- **AWS Account**: With S3 and Bedrock access
- **AWS CLI**: Configured with credentials
- **Git**: Latest version

**AWS Setup Required**:
1. Create S3 bucket: `Code2KG` (or customize name)
2. Enable Bedrock model access for Claude Sonnet 4.5
3. Configure AWS credentials: `aws configure`

See [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md) for detailed instructions.

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Neo4j credentials

# Run the server
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000
API Documentation: http://localhost:8000/docs

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local

# Run development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Usage

1. **Start both backend and frontend** (in separate terminals)
2. **Open the frontend** at http://localhost:3000
3. **Add a repository** by pasting a Git URL (e.g., https://github.com/user/repo.git)
4. **Select the repository** from the dropdown
5. **Explore the knowledge graph** visualization

## Development Roadmap

### Phase 1: MVP (Current)
- [x] Project structure
- [x] FastAPI backend setup
- [x] Next.js frontend setup
- [ ] Repository cloning and parsing
- [ ] Neo4j integration
- [ ] Basic graph visualization
- [ ] Repository dropdown selector

### Phase 2: Enhanced Features
- [ ] Multi-language support (Java, Go, C++, Rust)
- [ ] Semantic code search with embeddings
- [ ] Natural language query interface
- [ ] Real-time updates on git commits
- [ ] VSCode extension

### Phase 3: Production
- [ ] GitHub App integration
- [ ] Multi-tenant architecture
- [ ] Enterprise features (SSO, compliance)
- [ ] Performance optimization
- [ ] Kubernetes deployment

## API Endpoints

### Repositories
- `POST /api/repositories` - Add a new repository
- `GET /api/repositories` - List all repositories
- `GET /api/repositories/{id}` - Get repository details
- `GET /api/repositories/{id}/graph` - Get graph statistics

### Graph Queries (Coming Soon)
- `GET /api/repositories/{id}/query` - Natural language query

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## Research

See [docs/Code2KG_Research_Analysis_2025.md](docs/Code2KG_Research_Analysis_2025.md) for comprehensive research on:
- Code embedding models
- Competitive landscape
- Neo4j integration patterns
- Developer pain points
- Business model strategy

## License

MIT License - See [LICENSE](LICENSE) for details

## Contact

For questions or feedback, please open an issue on GitHub.

---

**Status**: MVP in Development
**Last Updated**: November 2025
