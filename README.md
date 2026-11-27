# Sistema de Agendamento

**Gerencie seus clientes, organize seus horários e simplifique seus agendamentos.**

API REST desenvolvida com Python e FastAPI para profissionais autônomos que desejam organizar seus serviços, disponibilidades e agendamentos em um único lugar.

## Sobre o projeto

Projeto desenvolvido para a disciplina de Programação Web Back-End, com foco na construção de uma API REST utilizando boas práticas de desenvolvimento, organização de código, autenticação e persistência de dados.

A proposta é desenvolver um sistema simples de agendamento, permitindo que um profissional gerencie seus próprios clientes, horários disponíveis, serviços e compromissos.

O desenvolvimento será incremental, priorizando inicialmente as funcionalidades essenciais para o funcionamento do sistema.

## Tecnologias

- **Python**: Linguagem de programação
- **FastAPI**: Framework para desenvolvimento da API
- **PostgreSQL**: Banco de dados relacional

## Funcionalidades

### MVP

- Cadastro de conta do profissional
- Autenticação de usuários
- Cadastro e gerenciamento de clientes (`Persons`)
- CRUD de horários disponíveis (`Slots`)
- CRUD de dias da semana disponíveis (`Available Days`)
- CRUD de serviços (`Services`)
- Criação e edição de agendamentos (`Appointments`)

## Autenticação

O sistema contará com autenticação baseada em JWT.

Cada conta será vinculada a um profissional, que poderá gerenciar seus próprios clientes, horários, serviços e agendamentos.

A estrutura interna do banco poderá manter uma entidade de empresa para organização e isolamento dos dados, sem que exista gerenciamento ou cadastro de empresas na interface ou na API do MVP.

## Modelo de dados

O banco de dados será desenvolvido utilizando PostgreSQL, com entidades organizadas para representar os principais recursos do sistema.

O diagrama abaixo apresenta a estrutura atual planejada:

```mermaid
erDiagram
    COMPANIES ||--o{ PERSON_COMPANIES : possui
    PERSONS ||--o{ PERSON_COMPANIES : vincula

    PERSONS ||--o| USERS : representa
    PERSONS ||--o{ SLOTS : disponibiliza
    PERSONS ||--o{ SERVICES : oferece

    COMPANIES ||--o{ ROLES : define
    ROLES ||--o{ USERS : atribui
    ROLES ||--o{ ROLE_PERMISSIONS : possui
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : compoe

    SLOTS ||--o{ AVAILABLE_DAYS : define
    SLOTS ||--o{ APPOINTMENTS : referencia

    SERVICES ||--o{ APPOINTMENTS : utilizado_em
    PERSONS ||--o{ APPOINTMENTS : cliente

    COMPANIES {
        integer id PK
        varchar name UK
        timestamp created_at
        timestamp updated_at
    }

    PERSONS {
        integer id PK
        varchar name
        date birth_date
        varchar email UK
        varchar phone_number
        timestamp created_at
        timestamp updated_at
    }

    PERSON_COMPANIES {
        integer company_id PK, FK
        integer person_id PK, FK
        timestamp created_at
        timestamp updated_at
    }

    USERS {
        integer id PK
        varchar username UK
        varchar password_hash
        integer role_id FK
        integer person_id FK, UK
        timestamp created_at
        timestamp updated_at
    }

    ROLES {
        integer id PK
        varchar name
        integer company_id FK
        timestamp created_at
        timestamp updated_at
    }

    PERMISSIONS {
        integer id PK
        varchar name UK
        timestamp created_at
        timestamp updated_at
    }

    ROLE_PERMISSIONS {
        integer role_id PK, FK
        integer permission_id PK, FK
        timestamp created_at
        timestamp updated_at
    }

    SLOTS {
        integer id PK
        integer person_id FK
        time start_time
        time end_time
        timestamp created_at
        timestamp updated_at
    }

    AVAILABLE_DAYS {
        integer id PK
        integer slot_id FK
        varchar day
        timestamp created_at
        timestamp updated_at
    }

    SERVICES {
        integer id PK
        integer person_id FK
        varchar name
        text description
        integer duration_minutes
        decimal price
        timestamp created_at
        timestamp updated_at
    }

    APPOINTMENTS {
        integer id PK
        integer slot_id FK
        integer service_id FK
        integer client_person_id FK
        date day
        time start_time
        time end_time
        varchar status
        timestamp created_at
        timestamp updated_at
    }
```

## Restrições de unicidade compostas

Além das chaves indicadas no diagrama, o banco deve aplicar estas restrições:

- `roles`: `UNIQUE (company_id, name)` — o nome de uma role precisa ser único dentro da mesma empresa, mas pode se repetir em empresas diferentes.
- `available_days`: `UNIQUE (slot_id, day)` — um mesmo dia da semana não pode ser cadastrado duas vezes para o mesmo slot.

## Observações

- `Weekday` e `AppointmentStatus` são Enums do Python, mas as colunas `available_days.day` e `appointments.status` são `VARCHAR` no PostgreSQL.
- `persons.email` é único: cada pessoa possui uma identidade única.
- `users.person_id` é único: uma pessoa pode ter no máximo uma conta de usuário.
- `person_companies` associa pessoas a empresas sem duplicar o registro da pessoa.
- `role_permissions` possui timestamps porque o model atual herda `TimestampMixin`.

## Estrutura do projeto

A aplicação seguirá uma **arquitetura em camadas (Layered Architecture)**, organizada para separar as responsabilidades da aplicação e facilitar sua manutenção e evolução.

```text
app/
├── core/
├── database/
├── routers/
├── services/
├── repositories/
├── models/
├── schemas/
└── main.py
```

### Responsabilidades

- **core:** configurações globais, segurança e recursos compartilhados da aplicação.
- **database:** configuração da conexão e integração com o banco de dados.
- **routers:** camada de apresentação, responsável pelos endpoints HTTP e recebimento das requisições.
- **services:** camada de negócio, responsável pelas regras de negócio e coordenação dos casos de uso.
- **repositories:** camada de persistência, responsável pelas consultas e operações de acesso aos dados.
- **models:** representação das entidades e tabelas do banco de dados utilizando SQLAlchemy.
- **schemas:** definição e validação dos dados de entrada e saída da API utilizando Pydantic.
- **main.py:** ponto de entrada da aplicação, responsável pela inicialização e configuração do FastAPI.

A separação das responsabilidades busca manter o código desacoplado, reutilizável e de fácil manutenção, seguindo princípios de engenharia de software como SOLID, DRY e KISS, sem introduzir abstrações desnecessárias.

## Objetivo

Construir uma API enxuta, funcional e bem estruturada, que resolva o problema central de organização de horários e agendamentos de um profissional autônomo.