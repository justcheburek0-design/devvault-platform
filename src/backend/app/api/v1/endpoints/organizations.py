"""Organization endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.organization import (
    OrganizationCreate, OrganizationUpdate, OrganizationResponse,
    OrganizationList, OrganizationMemberInvite, OrganizationMemberResponse
)
from app.services import (
    create_organization, get_organization,
    list_user_organizations, update_organization,
    add_organization_member, remove_organization_member,
    list_organization_members
)
from app.api import get_current_active_user

router = APIRouter()


@router.get("/", response_model=OrganizationList)
async def list_orgs(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List current user's organizations."""
    orgs = await list_user_organizations(db, current_user.id)
    return OrganizationList(
        total=len(orgs),
        page=1,
        page_size=len(orgs),
        items=[OrganizationResponse.model_validate(o) for o in orgs],
        has_next=False,
        has_prev=False,
    )


@router.post("/", response_model=OrganizationResponse, status_code=201)
async def create_org(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new organization."""
    org = await create_organization(
        db, name=data.name, slug=data.slug,
        creator_id=current_user.id, description=data.description
    )
    return org


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_org(
    org_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get organization details."""
    org = await get_organization(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_org(
    org_id: str,
    data: OrganizationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update organization."""
    org = await update_organization(db, org_id, data.model_dump(exclude_unset=True))
    return org


@router.get("/{org_id}/members")
async def list_members(
    org_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List organization members."""
    members = await list_organization_members(db, org_id)
    return {"total": len(members), "items": members}


@router.post("/{org_id}/members", status_code=201)
async def invite_member(
    org_id: str,
    data: OrganizationMemberInvite,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Invite a member to the organization."""
    # Find user by email/username
    from sqlalchemy import select
    from app.models import User as UserModel
    result = await db.execute(
        select(UserModel).where(
            (UserModel.email == data.email) | (UserModel.username == data.email)
        )
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    member = await add_organization_member(db, org_id, user.id, data.role)
    return {"message": "Member added", "member_id": member.id}


@router.delete("/{org_id}/members/{user_id}")
async def remove_member(
    org_id: str,
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a member from the organization."""
    await remove_organization_member(db, org_id, user_id)
    return {"message": "Member removed"}
