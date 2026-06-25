import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv
from openpyxl import Workbook, load_workbook

from app.models import Chamado

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

EXCEL_PATH = BASE_DIR / "chamados.xlsx"

HEADERS = [
    "ID",
    "Data de abertura",
    "Nome",
    "Bloco",
    "Apartamento",
    "Telefone",
    "E-mail",
    "Urgência",
    "Serviço",
    "Subcategoria",
    "Descrição",
    "Local do problema",
    "Data do agendamento",
    "Faixa de horário",
    "Deseja retorno",
    "Melhor contato",
    "Foto",
    "Status",
]


def append_chamado_to_excel(chamado: Chamado) -> None:
    if EXCEL_PATH.exists():
        workbook = load_workbook(EXCEL_PATH)
        sheet = workbook.active
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Chamados"
        sheet.append(HEADERS)

    sheet.append([
        chamado.id,
        chamado.criado_em.strftime("%d/%m/%Y %H:%M") if chamado.criado_em else "",
        chamado.nome,
        chamado.bloco,
        chamado.apartamento,
        chamado.telefone,
        chamado.email or "",
        chamado.urgencia,
        chamado.servico,
        chamado.subcategoria or "",
        chamado.descricao or "",
        chamado.local_problema or "",
        chamado.data_agendamento or "",
        chamado.faixa_horario or "",
        chamado.deseja_retorno or "",
        chamado.melhor_contato or "",
        chamado.foto_path or "",
        chamado.status,
    ])

    workbook.save(EXCEL_PATH)


def build_email_body(chamado: Chamado) -> str:
    return f"""
Novo chamado aberto no condomínio.

Número do chamado: {chamado.id}
Status: {chamado.status}

Morador: {chamado.nome}
Bloco/Apartamento: {chamado.bloco} / {chamado.apartamento}
Telefone/WhatsApp: {chamado.telefone}
E-mail: {chamado.email or '-'}
Urgência: {chamado.urgencia}

Serviço: {chamado.servico}
Subcategoria: {chamado.subcategoria or '-'}
Descrição: {chamado.descricao or '-'}
Local do problema: {chamado.local_problema or '-'}

Data do agendamento: {chamado.data_agendamento or '-'}
Faixa de horário: {chamado.faixa_horario or '-'}

Deseja retorno: {chamado.deseja_retorno or '-'}
Melhor contato: {chamado.melhor_contato or '-'}
Foto/arquivo: {chamado.foto_path or '-'}
""".strip()


def send_chamado_email(chamado: Chamado) -> None:
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    email_from = os.getenv("EMAIL_FROM", smtp_user or "")
    email_to = os.getenv("EMAIL_TO")

    if not all([smtp_host, smtp_user, smtp_password, email_from, email_to]):
        print("Configuração de e-mail incompleta. E-mail não enviado.")
        return

    try:
        message = EmailMessage()
        message["Subject"] = f"Novo chamado #{chamado.id} - {chamado.servico} - {chamado.urgencia}"
        message["From"] = email_from
        message["To"] = email_to
        message.set_content(build_email_body(chamado))

        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(message)

    except Exception as erro:
        print(f"Erro ao enviar e-mail: {erro}")


        