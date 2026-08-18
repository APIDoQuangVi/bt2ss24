from typing import Any
from fastapi import Depends
from app.database import *
from sqlalchemy.orm import Session
from app.models import *
from app.auth import *


class RoleChecker:

    def __init__(self, allowed_roles: list[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: dict = Depends(get_current_payload), db: Session = Depends(get_db)) -> dict:
        role_id = current_user.get("role_id")
        current_role = db.query(RoleModel).filter(
            RoleModel.id == role_id).first()

        # In ra terminal để debug
        print(f"--> User Role ID: {role_id}")
        print(
            f"--> Database Role Name: '{current_role.name if current_role else None}'")
        print(f"--> Allowed Roles: {self.allowed_roles}")

        if not current_role or current_role.name.upper() not in [r.upper() for r in self.allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền thực hiện hành động này!"
            )

        return current_user
