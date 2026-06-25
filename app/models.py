from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from app.database import Base


class Chamado(Base):
    __tablename__ = "chamados"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    bloco = Column(String(50), nullable=False)
    apartamento = Column(String(20), nullable=False)
    telefone = Column(String(30), nullable=False)
    email = Column(String(150), nullable=True)
    urgencia = Column(String(30), nullable=False)

    servico = Column(String(80), nullable=False)
    subcategoria = Column(String(120), nullable=True)
    descricao = Column(Text, nullable=True)
    local_problema = Column(String(120), nullable=True)

    data_agendamento = Column(String(20), nullable=True)
    faixa_horario = Column(String(30), nullable=True)

    deseja_retorno = Column(String(10), nullable=True)
    melhor_contato = Column(String(150), nullable=True)

    foto_path = Column(String(255), nullable=True)

    status = Column(String(40), nullable=False, default="Aberto")
    criado_em = Column(DateTime, default=datetime.utcnow)
