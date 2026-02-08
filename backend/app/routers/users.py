"""
CARES-Transit - Users API Router
"""
from fastapi import APIRouter, HTTPException
from typing import List

from ..models import UserProfile, UserCreate, UserUpdate, UserResponse
from ..services import get_user_service

router = APIRouter()


@router.post("/", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    """Create a new user profile."""
    service = get_user_service()
    user = await service.create_user(user_data)
    
    if user:
        return UserResponse(success=True, message="User created", user=user)
    raise HTTPException(status_code=500, detail="Failed to create user")


@router.get("/", response_model=List[UserProfile])
async def list_users():
    """List all users."""
    service = get_user_service()
    return await service.get_all_users()


@router.get("/{user_id}", response_model=UserProfile)
async def get_user(user_id: str):
    """Get user by ID."""
    service = get_user_service()
    user = await service.get_user(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, updates: UserUpdate):
    """Update user profile."""
    service = get_user_service()
    user = await service.update_user(user_id, updates)
    
    if user:
        return UserResponse(success=True, message="User updated", user=user)
    raise HTTPException(status_code=404, detail="User not found")


@router.get("/{user_id}/personalization")
async def get_personalization(user_id: str):
    """Get user's personalization vector U_p."""
    service = get_user_service()
    vector = await service.get_personalization_vector(user_id)
    
    if not vector:
        raise HTTPException(status_code=404, detail="User not found")
    return vector
