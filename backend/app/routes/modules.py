from fastapi import APIRouter, Depends, status

from app.core.permissions import get_optional_user_payload, require_instructor
from app.schemas.module import ModuleCreate, ModuleResponse
from app.services.access_service import (
    course_id_for_module,
    ensure_can_edit_course,
    ensure_course_visible,
)
from app.services.module_service import (
    create_module,
    delete_module,
    get_module,
    list_modules_by_course,
)

router = APIRouter(prefix="/modules", tags=["Modules"])

# Le programme (titres des modules) est public pour un cours actif ; l'écriture est réservée.


@router.post("/", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
async def create(payload: ModuleCreate, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(payload.course_id, token)
    return await create_module(payload)


@router.get("/course/{course_id}", response_model=list[ModuleResponse])
async def course_modules(
    course_id: str,
    viewer: dict | None = Depends(get_optional_user_payload),
):
    await ensure_course_visible(course_id, viewer)
    return await list_modules_by_course(course_id)


@router.get("/{module_id}", response_model=ModuleResponse)
async def get_one(
    module_id: str,
    viewer: dict | None = Depends(get_optional_user_payload),
):
    await ensure_course_visible(await course_id_for_module(module_id), viewer)
    return await get_module(module_id)


@router.delete("/{module_id}")
async def remove(module_id: str, token: dict = Depends(require_instructor)):
    await ensure_can_edit_course(await course_id_for_module(module_id), token)
    return await delete_module(module_id)
