"""Project endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    ProjectListResponse, ProjectInviteMember, ProjectMemberRoleUpdate
)
from app.services import (
    create_project, get_project, list_organization_projects,
    update_project, delete_project
)
from app.api import get_current_active_user

router = APIRouter()


@router.get("/", response_model=ProjectListResponse)
async def list_projects(
    organization_id: str = Query(...),
    search: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List projects in an organization."""
    projects, total = await list_organization_projects(
        db, organization_id, search=search, page=page, page_size=page_size
    )
    return ProjectListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[ProjectResponse.model_validate(p) for p in projects],
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_new_project(
    data: ProjectCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new project."""
    project = await create_project(db, data.model_dump(), current_user.id)
    return project


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project_detail(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get project details."""
    project = await get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project_endpoint(
    project_id: str,
    data: ProjectUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a project."""
    project = await update_project(db, project_id, data.model_dump(exclude_unset=True))
    return project


@router.delete("/{project_id}", status_code=204)
async def delete_project_endpoint(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a project."""
    await delete_project(db, project_id)
    return None


@router.get("/{project_id}/members")
async def list_project_members(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List project members."""
    from app.models import ProjectMember, User as UserModel
    result = await db.execute(
        select(ProjectMember, UserModel)
        .join(UserModel, ProjectMember.user_id == UserModel.id)
        .where(ProjectMember.project_id == project_id)
    )
    members = []
    for pm, u in result.all():
        members.append({
            "id": pm.id,
            "user_id": pm.user_id,
            "username": u.username,
            "full_name": u.full_name,
            "role": pm.role,
            "added_at": pm.added_at,
        })
    return {"total": len(members), "items": members}


@router.post("/{project_id}/members")
async def invite_project_member(
    project_id: str,
    data: ProjectInviteMember,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Invite a member to the project."""
    from sqlalchemy import select
    from app.models import User as UserModel, ProjectMember
    result = await db.execute(
        select(UserModel).where(
            (UserModel.email == data.username_or_email)
            | (UserModel.username == data.username_or_email)
        )
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    member = ProjectMember(
        project_id=project_id,
        user_id=user.id,
        role=data.role,
        added_by=current_user.id,
    )
    db.add(member)
    await db.flush()
    return {"message": "Member added", "member_id": member.id}
