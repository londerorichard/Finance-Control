from fastapi import APIRouter, HTTPException, Depends

from app.schemas import UserUpdate, UserResponse, CurrentUser

from app.repositories.user_repository import (
    update_user_profile,
    delete_user_account
)

from app.auth.dependency import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me", response_model=UserResponse)
def get_user_profile_endpoint(
    current_user: dict = Depends(get_current_user)
) -> UserResponse:

    return UserResponse(
        id=current_user["id"],
        email=current_user["email"]
    )


@router.put("/update", response_model=UserResponse)
def update_user_profile_endpoint(
    user_data: UserUpdate,
    current_user: CurrentUser = Depends(get_current_user)
) -> UserResponse:

    user_id = current_user["id"]

    updated_user = update_user_profile(
        user_id,
        user_data.email
    )

    if updated_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return UserResponse(
        id=updated_user["id"],
        email=updated_user["email"]
    )


@router.delete("/delete-profile")
def delete_user_profile_endpoint(
    current_user: CurrentUser = Depends(get_current_user)
) -> dict[str, str]:

    user_id = current_user["id"]

    deleted = delete_user_account(user_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "success": "Account successfully deleted"
    }