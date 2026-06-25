# Central de Chamados do Condomínio

Sistema web em Python para abertura de chamados de manutenção, atendimento, reclamações e agendamentos.

## Recursos

- Formulário para moradores
- Campos obrigatórios: nome, bloco, apartamento, telefone e urgência
- Lógica condicional por tipo de serviço
- Agendamento para interfone
- Bloqueio de sábado, domingo e datas passadas no frontend
- Upload de foto para infraestrutura
- Banco SQLite local
- Painel administrativo simples
- Envio automático de e-mail via SMTP
- Geração automática de planilha Excel `chamados.xlsx`
- Exportação da planilha pelo painel administrativo

## Como executar no Windows PowerShell

Entre na pasta do projeto:

```powershell
cd condominio_forms
```

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Configurar envio por e-mail

Copie o arquivo `.env.example` e renomeie para `.env`.

No Gmail, use uma senha de app, não a senha normal da conta.

Exemplo:

```text
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=lucanascimentos@gmail.com
SMTP_PASSWORD=SUA_SENHA_DE_APP_DO_GMAIL
EMAIL_FROM=lucanascimentos@gmail.com
EMAIL_TO=lucanascimentos@gmail.com
```

## Rodar o servidor

```powershell
python -m uvicorn app.main:app --reload
```

Acesse no navegador:

```text
http://127.0.0.1:8000
```

Painel administrativo:

```text
http://127.0.0.1:8000/admin
```

Exportar Excel:

```text
http://127.0.0.1:8000/admin/exportar-excel
```

## Google Sheets

Nesta versão, o sistema gera Excel automaticamente. Para Google Sheets, há dois caminhos:

1. Subir o arquivo Excel manualmente no Google Drive e abrir como Google Sheets.
2. Integrar depois com a API do Google Sheets usando credenciais de serviço.

Para um MVP, a planilha Excel automática é mais simples e estável.
