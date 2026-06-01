# DevVault

DevVault is a production-grade secrets management platform. It provides AES-256-GCM
encryption at rest, secret versioning, RBAC access control, audit logging,
webhook notifications, and an API-first design.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   React UI  │────▶│  FastAPI API │────▶│  PostgreSQL  │
│  (TS + Vite)│     │   (Python)   │     │  + SQLAlchemy│
└─────────────┘     └──────┬───────┘     └──────────────────┘
                           │
                    ┌──────┴───────┐
                    │  AES-256-GCM │
                    │  Encryption  │
                    └──────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or SQLite for development)

### Backend

```bash
cd src/backend
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://user:pass@localhost/devvault"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export ENCRYPTION_KEY="$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd src/frontend
npm install
npm run dev
```

### CLI

```bash
pip install devvault-cli
devvault login --url http://localhost:8000
devvault secrets list --environment production
devvault secrets set DATABASE_URL postgres://... --environment production
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./devvault.db` | Database URL |
| `SECRET_KEY` | _(required)_ | JWT signing key |
| `ENCRYPTION_KEY` | _(required)_ | AES encryption key |
| `REDIS_URL` | `redis://localhost:6379` | Redis for caching |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed CORS origins |
| `LOG_LEVEL` | `info` | Logging level |

## API

See `http://localhost:8000/docs` for interactive Swagger documentation.

## Security

- AES-256-GCM encryption for all secrets at rest
- TLS 1.3 required in production
- JWT access + refresh tokens
- API key authentication (X-API-Key header)
- RBAC with owner, admin, viewer roles
- Audit logging for all operations
- Secret rotation with configurable intervals
- Secret versioning with rollback capability

## License

MIT
