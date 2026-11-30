from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.models.role import Role
from app.models.role_permission import RolePermission


class RoleRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, role: Role) -> Role:
        self.db.add(role)
        self.db.flush()

        return role

    def get_by_id(self, role_id: int) -> Role:
        return self.db.get_one(Role, role_id)

    def grant_all_permissions(self, role_id: int) -> None:
        permission_ids = self.db.scalars(select(Permission.id)).all()

        self.db.add_all(
            RolePermission(role_id=role_id, permission_id=permission_id)
            for permission_id in permission_ids
        )
        self.db.flush()

    def get_permission_names(self, role_id: int) -> set[str]:
        statement = (
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .where(RolePermission.role_id == role_id)
        )

        return set(self.db.scalars(statement).all())
