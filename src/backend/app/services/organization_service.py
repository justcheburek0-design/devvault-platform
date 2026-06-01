"""Organization management service."""
from datetime import datetime
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models import Organization, OrganizationMember, Project


async def create_organization(
    db: AsyncSession, name: str, slug: str, creator_id: str,
    description: Optional[str] = None
) -> Organization:
    existing = await db.execute(
        select(Organization).where(Organization.slug == slug)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Organization slug already taken")

    org = Organization(
        name=name,
        slug=slug,
        description=description,
    )
    db.add(org)
    await db.flush()

    # Add creator as owner
    member = OrganizationMember(
        organization_id=org.id,
        user_id=creator_id,
        role="owner",
    )
    db.add(member)
    await db.flush()
    await db.refresh(org)
    return org


async def get_organization(db: AsyncSession, org_id: str) -> Optional[Organization]:
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    return result.scalar_one_or_none()


async def list_user_organizations(
    db: AsyncSession, user_id: str
) -> list[Organization]:
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember, Organization.id == OrganizationMember.organization_id)
        .where(OrganizationMember.user_id == user_id)
        .order_by(Organization.created_at.desc())
    )
    return list(result.scalars().all())


async def update_organization(
    db: AsyncSession, org_id: str, data: dict
) -> Organization:
    org = await get_organization(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    for field in ["name", "description", "billing_email", "plan", "logo_url"]:
        if field in data and data[field] is not None:
            setattr(org, field, data[field])

    await db.flush()
    await db.refresh(org)
    return org


async def add_organization_member(
    db: AsyncSession, org_id: str, user_id: str, role: str = "member"
) -> OrganizationMember:
    existing = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="User is already a member")

    member = OrganizationMember(
        organization_id=org_id,
        user_id=user_id,
        role=role,
    )
    db.add(member)
    await db.flush()
    await db.refresh(member)
    return member


async def remove_organization_member(
    db: AsyncSession, org_id: str, user_id: str
) -> bool:
    result = await db.execute(
        select(OrganizationMember).where(
            OrganizationMember.organization_id == org_id,
            OrganizationMember.user_id == user_id,
        )
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    await db.delete(member)
    return True


async def list_organization_members(
    db: AsyncSession, org_id: str
) -> list[dict]:
    from app.models import User
    result = await db.execute(
        select(OrganizationMember, User)
        .join(User, OrganizationMember.user_id == User.id)
        .where(OrganizationMember.organization_id == org_id)
        .order_by(OrganizationMember.joined_at)
    )
    rows = result.all()
    return [
        {
            "id": m.id,
            "organization_id": m.organization_id,
            "user_id": m.user_id,
            "username": u.username,
            "full_name": u.full_name,
            "email": u.email,
            "role": m.role,
            "joined_at": m.joined_at,
        }
        for m, u in rows
    ]
