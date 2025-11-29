# Code2KG Frontend

Next.js frontend for the Code2KG knowledge graph explorer.

## Features

- Repository selection dropdown
- Knowledge graph visualization
- Natural language query interface
- Real-time graph statistics

## Setup

1. Install dependencies:
```bash
npm install
```

2. Configure environment:
```bash
cp .env.example .env.local
# Edit .env.local if needed
```

3. Run the development server:
```bash
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Styling**: Tailwind CSS
- **Language**: TypeScript
- **API Client**: Axios
- **Graph Visualization**: React Force Graph + D3.js (coming soon)

## Project Structure

```
frontend/
├── app/
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Home page
│   └── globals.css      # Global styles
├── components/
│   ├── RepositorySelector.tsx
│   └── GraphViewer.tsx
└── lib/
    └── api.ts           # API client (future)
```
