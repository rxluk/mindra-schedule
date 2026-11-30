import logging

from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.company import Company
from app.models.person import Person
from app.models.role import Role, RoleName
from app.models.user import User
from app.repository.company_repository import CompanyRepository
from app.repository.person_repository import PersonRepository
from app.repository.role_repository import RoleRepository
from app.repository.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest


logger = logging.getLogger(__name__)


class AuthService:
    def __init__(
        self,
        db: Session,
        user_repository: UserRepository,
        role_repository: RoleRepository,
        person_repository: PersonRepository,
        company_repository: CompanyRepository,
    ):
        self.db = db
        self.user_repository = user_repository
        self.role_repository = role_repository
        self.person_repository = person_repository
        self.company_repository = company_repository

    def register(self, data: RegisterRequest) -> User:
        try:
            if self.user_repository.get_by_username(data.username):
                raise ValueError("Username is already taken.")

            person = self.person_repository.get_by_email(data.email)

            if person and self.user_repository.get_by_person_id(person.id):
                raise ValueError("Email is already registered.")

            company = self.company_repository.create(Company(name=data.username))

            if person is None:
                person = self.person_repository.create(
                    Person(**data.model_dump(exclude={"username", "password"}))
                )

            self.person_repository.add_to_company(person.id, company.id)

            role = self.role_repository.create(
                Role(name=RoleName.PROFESSIONAL.value, company_id=company.id)
            )
            self.role_repository.grant_all_permissions(role.id)

            user = self.user_repository.create(
                User(
                    username=data.username,
                    password_hash=hash_password(data.password),
                    role_id=role.id,
                    person_id=person.id,
                )
            )

            self.db.commit()
            return user

        except ValueError:
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to register user")
            raise

    def login(self, data: LoginRequest) -> str | None:
        user = self.user_repository.get_by_username(data.username)

        if user is None or not verify_password(data.password, user.password_hash):
            return None

        role = self.role_repository.get_by_id(user.role_id)

        return create_access_token(user.id, user.person_id, role.company_id)

    def get_user(self, user_id: int) -> User | None:
        return self.user_repository.get_by_id(user_id)

    def get_permissions(self, role_id: int) -> set[str]:
        return self.role_repository.get_permission_names(role_id)
