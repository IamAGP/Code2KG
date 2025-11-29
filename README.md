# Code2KG

Transform code repositories into queryable knowledge graphs with natural language interaction.

## Overview

Code2KG is a platform that converts Git repositories into Neo4j knowledge graphs, enabling developers to understand code structure, dependencies, and relationships through an intuitive visual interface and conversational queries.

### Key Features (MVP)

- **Repository Analysis**: Clone and analyze Git repositories from URL
- **Knowledge Graph Generation**: Extract code relationships (imports, calls, inheritance)
- **Visual Exploration**: Interactive graph visualization
- **Repository Management**: Dropdown selector for multiple repositories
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
- **Database**: Neo4j (Graph Database)
- **Code Parsing**: Tree-sitter, GitPython
- **API Docs**: OpenAPI/Swagger

### Frontend
- **Framework**: Next.js 14 (React)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Visualization**: React Force Graph + D3.js

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Neo4j 5.x (or use Neo4j AuraDB free tier)
- Git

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
