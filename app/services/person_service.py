
import logging

from sqlalchemy.orm import Session

from app.models.person import Person
from app.repository.person_repository import PersonRepository
from app.schemas.person import PersonCreate, PersonUpdate


logger = logging.getLogger(__name__)


class PersonService:
    def __init__(
        self,
        db: Session,
        person_repository: PersonRepository,
    ):
        self.db = db
        self.person_repository = person_repository

    def create(
        self,
        company_id: int,
        person_data: PersonCreate,
    ) -> Person:
        try:
            existing_person = self.person_repository.get_by_email(
                person_data.email
            )

            if existing_person:
                linked_person = self.person_repository.get_by_id(
                    company_id,
                    existing_person.id,
                )

                if linked_person:
                    raise ValueError(
                        "Person is already registered in this company."
                    )

                logger.info("Person %s linked to company %s", existing_person.id, company_id)

                person = existing_person

            else:
                person = Person(**person_data.model_dump())
                person = self.person_repository.create(person)

            self.person_repository.add_to_company(
                person.id,
                company_id,
            )

            self.db.commit()
            return person

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to create person in company %s", company_id)
            raise

    def get_by_id(
        self,
        company_id: int,
        person_id: int,
    ) -> Person:
        person = self.person_repository.get_by_id(
            company_id,
            person_id,
        )

        if person is None:
            raise LookupError("Person not found.")

        return person

    def get_all(self, company_id: int) -> list[Person]:
        return self.person_repository.get_by_company(company_id)

    def update(
        self,
        company_id: int,
        person_id: int,
        person_data: PersonUpdate,
    ) -> Person:
        try:
            person = self.get_by_id(company_id, person_id)

            existing_person = self.person_repository.get_by_email(
                person_data.email
            )

            if existing_person and existing_person.id != person.id:
                raise ValueError("Email is already registered.")

            for field, value in person_data.model_dump().items():
                setattr(person, field, value)

            self.person_repository.update(person)

            self.db.commit()
            return person

        except (LookupError, ValueError):
            self.db.rollback()
            raise

        except Exception:
            self.db.rollback()
            logger.exception("Failed to update person %s", person_id)
            raise
