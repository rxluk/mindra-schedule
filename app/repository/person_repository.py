
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.person import Person
from app.models.person_company import PersonCompany


class PersonRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, person: Person) -> Person:
        self.db.add(person)
        self.db.flush()

        return person

    def add_to_company(
        self,
        person_id: int,
        company_id: int,
    ) -> PersonCompany:
        person_company = PersonCompany(
            person_id=person_id,
            company_id=company_id,
        )

        self.db.add(person_company)
        self.db.flush()

        return person_company

    def get_by_id(
        self,
        company_id: int,
        person_id: int,
    ) -> Person | None:
        statement = (
            select(Person)
            .join(PersonCompany)
            .where(
                PersonCompany.company_id == company_id,
                Person.id == person_id,
            )
        )

        return self.db.scalar(statement)

    def get_by_company(self, company_id: int) -> list[Person]:
        statement = (
            select(Person)
            .join(PersonCompany)
            .where(PersonCompany.company_id == company_id)
            .order_by(Person.name)
        )

        return list(self.db.scalars(statement).all())

    def get_by_email(self, email: str) -> Person | None:
        statement = select(Person).where(Person.email == email)

        return self.db.scalar(statement)

    def update(self, person: Person) -> Person:
        self.db.flush()

        return person

    def delete(self, person: Person) -> None:
        self.db.delete(person)
        self.db.flush()
