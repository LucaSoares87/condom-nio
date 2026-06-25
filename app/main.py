import os
import secrets
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Chamado
from app.services import EXCEL_PATH, append_chamado_to_excel, send_chamado_email

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Central de Chamados do Condomínio")
security = HTTPBasic()
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


STATUS_VALIDOS = ["Aberto", "Em análise", "Em andamento", "Concluído", "Cancelado"]


def verificar_admin(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    usuario_correto = os.getenv("ADMIN_USERNAME", "admin")
    senha_correta = os.getenv("ADMIN_PASSWORD", "admin123")

    usuario_ok = secrets.compare_digest(credentials.username, usuario_correto)
    senha_ok = secrets.compare_digest(credentials.password, senha_correta)

    if not (usuario_ok and senha_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos.",
            headers={"WWW-Authenticate": "Basic"},
        )

    return credentials.username


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/chamados")
async def criar_chamado(
    nome: str = Form(...),
    bloco: str = Form(...),
    apartamento: str = Form(...),
    telefone: str = Form(...),
    email: Optional[str] = Form(None),
    urgencia: str = Form(...),
    servico: str = Form(...),
    subcategoria: Optional[str] = Form(None),
    descricao: Optional[str] = Form(None),
    local_problema: Optional[str] = Form(None),
    data_agendamento: Optional[str] = Form(None),
    faixa_horario: Optional[str] = Form(None),
    deseja_retorno: Optional[str] = Form(None),
    melhor_contato: Optional[str] = Form(None),
    foto: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    foto_path = None

    if foto and foto.filename:
        safe_name = foto.filename.replace(" ", "_")
        file_path = UPLOAD_DIR / safe_name

        counter = 1
        while file_path.exists():
            stem = Path(safe_name).stem
            suffix = Path(safe_name).suffix
            file_path = UPLOAD_DIR / f"{stem}_{counter}{suffix}"
            counter += 1

        content = await foto.read()
        file_path.write_bytes(content)
        foto_path = f"/uploads/{file_path.name}"

    chamado = Chamado(
        nome=nome,
        bloco=bloco,
        apartamento=apartamento,
        telefone=telefone,
        email=email,
        urgencia=urgencia,
        servico=servico,
        subcategoria=subcategoria,
        descricao=descricao,
        local_problema=local_problema,
        data_agendamento=data_agendamento,
        faixa_horario=faixa_horario,
        deseja_retorno=deseja_retorno,
        melhor_contato=melhor_contato,
        foto_path=foto_path,
        status="Aberto",
    )

    db.add(chamado)
    db.commit()
    db.refresh(chamado)

    append_chamado_to_excel(chamado)
    send_chamado_email(chamado)

    return RedirectResponse(url=f"/sucesso/{chamado.id}", status_code=303)


@app.get("/sucesso/{chamado_id}", response_class=HTMLResponse)
def sucesso(chamado_id: int, request: Request, db: Session = Depends(get_db)):
    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    return templates.TemplateResponse(
        "sucesso.html",
        {"request": request, "chamado": chamado},
    )


@app.get("/admin", response_class=HTMLResponse)
def admin(
    request: Request,
    db: Session = Depends(get_db),
    usuario_admin: str = Depends(verificar_admin),
):
    chamados = db.query(Chamado).order_by(Chamado.criado_em.desc()).all()
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "chamados": chamados,
            "status_validos": STATUS_VALIDOS,
            "usuario_admin": usuario_admin,
        },
    )


@app.post("/admin/chamados/{chamado_id}/status")
def atualizar_status_chamado(
    chamado_id: int,
    novo_status: str = Form(...),
    db: Session = Depends(get_db),
    usuario_admin: str = Depends(verificar_admin),
):
    if novo_status not in STATUS_VALIDOS:
        raise HTTPException(status_code=400, detail="Status inválido.")

    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()
    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado.")

    chamado.status = novo_status
    db.commit()

    return RedirectResponse(url="/admin", status_code=303)


@app.get("/admin/exportar-excel")
def exportar_excel(usuario_admin: str = Depends(verificar_admin)):
    if not EXCEL_PATH.exists():
        return RedirectResponse(url="/admin", status_code=303)

    return FileResponse(
        path=EXCEL_PATH,
        filename="chamados_condominio.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
