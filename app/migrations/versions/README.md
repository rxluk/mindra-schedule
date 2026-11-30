# Criar migration automática
python3 -m alembic revision --autogenerate -m "description"

# Criar migration manual
python3 -m alembic revision -m "description"

# Aplicar tudo que está pendente
python3 -m alembic upgrade head

# Ver histórico
python3 -m alembic history

# Ver revisão aplicada
python3 -m alembic current

# Ver última revisão disponível
python3 -m alembic heads

# Verificar diferenças entre models e banco
python3 -m alembic check

# Reverter uma migration
python3 -m alembic downgrade -1