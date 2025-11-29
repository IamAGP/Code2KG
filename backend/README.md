# Code2KG Backend

FastAPI backend for converting code repositories into knowledge graphs.

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your Neo4j credentials
```

4. Run the development server:
```bash
uvicorn app.main:app --reload --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/          # API routes
│   ├── models/       # Pydantic models
│   ├── services/     # Business logic
│   ├── config.py     # Configuration
│   └── main.py       # Application entry point
├── requirements.txt
└── .env.example
```
