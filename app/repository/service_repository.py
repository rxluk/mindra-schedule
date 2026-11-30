
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.person import Person
from app.models.person_company import PersonCompany
from app.models.service import Service


class ServiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, service: Service) -> Service:
        self.db.add(service)
        self.db.flush()
        return service

    def get_by_id(
        self,
        company_id: int,
        service_id: int,
    ) -> Service | None:
        statement = (
            select(Service)
            .join(Person, Service.person_id == Person.id)
            .join(PersonCompany, PersonCompany.person_id == Person.id)
            .where(
                PersonCompany.company_id == company_id,
                Service.id == service_id,
            )
        )

        return self.db.scalar(statement)

    def get_by_company(self, company_id: int) -> list[Service]:
        statement = (
            select(Service)
            .join(Person, Service.person_id == Person.id)
            .join(PersonCompany, PersonCompany.person_id == Person.id)
            .where(PersonCompany.company_id == company_id)
            .order_by(Service.name)
        )

        return list(self.db.scalars(statement).all())

    def get_by_person(
        self,
        company_id: int,
        person_id: int,
    ) -> list[Service]:
        statement = (
            select(Service)
            .join(Person, Service.person_id == Person.id)
            .join(PersonCompany, PersonCompany.person_id == Person.id)
            .where(
                PersonCompany.company_id == company_id,
                Service.person_id == person_id,
            )
            .order_by(Service.name)
        )

        return list(self.db.scalars(statement).all())

    def update(self, service: Service) -> Service:
        self.db.flush()
        return service

    def delete(self, service: Service) -> None:
        self.db.delete(service)
        self.db.flush()
