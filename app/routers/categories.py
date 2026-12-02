from fastapi import APIRouter, HTTPException, Depends

from app.schemas import (
    CreateCategory,
    UpdateCategory,
    ResponseCategory,
    CurrentUser
)

from app.auth.dependency import get_current_user

from app.repositories.categories_repository import (
    create_category,
    list_categories,
    get_category_by_id,
    get_category_by_name,
    update_category,
    delete_category,
)


router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/create", response_model=ResponseCategory, status_code=201)
def create_category_endpoint(
    new_category: CreateCategory,
    current_user: CurrentUser = Depends(get_current_user)
) -> ResponseCategory:

    category_id = create_category(
        name=new_category.name,
        user_id=current_user["id"]
    )

    return ResponseCategory(
        id=category_id,
        name=new_category.name
    )


@router.get("/list", response_model=list[ResponseCategory])
def list_categories_endpoint(
    current_user: CurrentUser = Depends(get_current_user)
) -> list[ResponseCategory]:

    categories = list_categories(
        user_id=current_user["id"]
    )

    return [
        ResponseCategory(
            id=category["id"],
            name=category["name"]
        )
        for category in categories
    ]


@router.get("/get-by-name", response_model=ResponseCategory)
def get_category_by_name_endpoint(
    category_name: str,
    current_user: CurrentUser = Depends(get_current_user)
) -> ResponseCategory:

    category = get_category_by_name(
        category_name,
        current_user["id"]
    )

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return ResponseCategory(
        id=category["id"],
        name=category["name"]
    )


@router.get("/get-by-id/{category_id}", response_model=ResponseCategory)
def get_category_by_id_endpoint(
    category_id: int,
    current_user: CurrentUser = Depends(get_current_user)
) -> ResponseCategory:

    category = get_category_by_id(
        category_id,
        current_user["id"]
    )

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return ResponseCategory(
        id=category["id"],
        name=category["name"]
    )


@router.put("/{category_id}", response_model=ResponseCategory)
def update_category_endpoint(
    category_id: int,
    category_updated: UpdateCategory,
    current_user: CurrentUser = Depends(get_current_user)
) -> ResponseCategory:

    updated = update_category(
        category_updated,
        current_user["id"]
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    category = get_category_by_id(
        category_id,
        current_user["id"]
    )

    return ResponseCategory(
        id=category["id"],
        name=category["name"]
    )


@router.delete("/{category_id}")
def delete_category_endpoint(
    category_id: int,
    current_user: CurrentUser = Depends(get_current_user)
) -> dict[str, str]:

    deleted = delete_category(
        category_id,
        current_user["id"]
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return {
        "success": f"Category {category_id} successfully deleted"
    }