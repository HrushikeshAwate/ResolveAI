from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

# from app.core.ownership import get_current_organization_id
# from app.core.ownership import get_current_organization_id
from app.models.organization import Organization

from app.core.auth import get_current_user
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.db.dependencies import get_db
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    existing_user = (
        db.query(User)
        .filter(User.email == user_data.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    organization = Organization(
        name=f"{user_data.full_name or user_data.email}'s Organization"
    )

    db.add(organization)
    db.flush()

    user = User(
        organization_id=organization.id,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        full_name=user_data.full_name,
        role="user",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_current_organization_id(
    current_user: User = Depends(get_current_user),
) -> int:
    if current_user.organization_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not associated with an organization",
        )

    return current_user.organization_id

@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.email == user_data.email)
        .first()
    )

    if user is None or not verify_password(
        user_data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.get("/my-organization")
def get_my_organization(
    organization_id: int = Depends(get_current_organization_id),
    db: Session = Depends(get_db),
):
    organization = (
        db.query(Organization)
        .filter(Organization.id == organization_id)
        .first()
    )

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    return {
        "id": organization.id,
        "name": organization.name,
    }