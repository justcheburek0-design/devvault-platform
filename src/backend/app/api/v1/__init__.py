"""API v1 router - combines all endpoint routers."""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth, users, organizations, projects, environments,
    secrets, audit, webhooks, api_keys, folders, health
)

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(organizations.router, prefix="/organizations", tags=["Organizations"])
router.include_router(projects.router, prefix="/projects", tags=["Projects"])
router.include_router(environments.router, prefix="/environments", tags=["Environments"])
router.include_router(secrets.router, prefix="/secrets", tags=["Secrets"])
router.include_router(audit.router, prefix="/audit", tags=["Audit Logs"])
router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
router.include_router(api_keys.router, prefix="/api-keys", tags=["API Keys"])
router.include_router(folders.router, prefix="/folders", tags=["Folders"])
router.include_router(health.router, prefix="/health", tags=["Health"])
