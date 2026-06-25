from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, Form, UploadFile, File, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Chamado
from app.services import append_chamado_to_excel, send_chamado_email, EXCEL_PATH

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Central de Chamados do Condomínio")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


from fastapi.templating import Jinja2Templates
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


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
def admin(request: Request, db: Session = Depends(get_db)):
    chamados = db.query(Chamado).order_by(Chamado.criado_em.desc()).all()
    return templates.TemplateResponse(
        "admin.html",
        {"request": request, "chamados": chamados},
    )



@app.get("/admin/exportar-excel")
def exportar_excel():
    if not EXCEL_PATH.exists():
        return RedirectResponse(url="/admin", status_code=303)

    return FileResponse(
        path=EXCEL_PATH,
        filename="chamados_condominio.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
