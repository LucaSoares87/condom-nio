const servico = document.getElementById("servico");
const subcategoria = document.getElementById("subcategoria");
const dataAgendamento = document.getElementById("data_agendamento");
const faixaHorario = document.getElementById("faixa_horario");
const descricao = document.getElementById("descricao");
const desejaRetorno = document.getElementById("deseja_retorno");
const melhorContatoBox = document.getElementById("box-melhor-contato");

const boxes = {
    subcategoria: document.getElementById("box-subcategoria"),
    agendamento: document.getElementById("box-agendamento"),
    descricao: document.getElementById("box-descricao"),
    foto: document.getElementById("box-foto"),
    local: document.getElementById("box-local"),
    retorno: document.getElementById("box-retorno"),
};

const opcoesPorServico = {
    "Interfone": [
        "Mudo",
        "Sem sinal",
        "Ruído / Chiado",
        "Não abre portão",
        "Intermitente",
        "Outro",
    ],
    "Infraestrutura": [
        "Infiltração",
        "Vazamento",
        "Dano ao patrimônio - bloco",
        "Dano ao patrimônio individual",
        "Trinca / rachadura",
        "Piso quebrado",
        "Problema estrutural",
        "Outro",
    ],
    "Reclame Aqui": [
        "Barulho",
        "Vizinhança",
        "Atendimento",
        "Limpeza",
        "Segurança",
        "Portaria",
        "Infraestrutura",
        "Outro",
    ],
    "Portaria": [
        "Entrega não recebida",
        "Visitante",
        "Controle de acesso",
        "Tag / cartão",
        "Outro",
    ],
    "Elétrica": [
        "Falta de energia",
        "Curto",
        "Iluminação externa",
        "Disjuntor",
        "Outro",
    ],
    "Hidráulica": [
        "Vazamento",
        "Entupimento",
        "Caixa d’água",
        "Pressão baixa",
        "Outro",
    ],
    "Limpeza / Área Comum": [
        "Corredor",
        "Elevador",
        "Escada",
        "Lixo",
        "Garagem",
        "Outro",
    ],
    "Segurança": [
        "Portão",
        "Câmera",
        "Acesso indevido",
        "Iluminação",
        "Outro",
    ],
};

function esconderTodos() {
    Object.values(boxes).forEach((box) => {
        box.style.display = "none";
    });

    subcategoria.required = false;
    dataAgendamento.required = false;
    faixaHorario.required = false;
    descricao.required = false;
}

function preencherSubcategorias(opcoes) {
    subcategoria.innerHTML = '<option value="">Selecione</option>';

    opcoes.forEach((opcao) => {
        const option = document.createElement("option");
        option.value = opcao;
        option.textContent = opcao;
        subcategoria.appendChild(option);
    });
}

function atualizarFormulario() {
    esconderTodos();

    const valor = servico.value;

    if (!valor) {
        return;
    }

    if (opcoesPorServico[valor]) {
        preencherSubcategorias(opcoesPorServico[valor]);
        boxes.subcategoria.style.display = "block";
        subcategoria.required = true;
    }

    if (valor === "Interfone") {
        boxes.agendamento.style.display = "block";
        boxes.descricao.style.display = "block";
        dataAgendamento.required = true;
        faixaHorario.required = true;
        return;
    }

    if (valor === "Infraestrutura") {
        boxes.local.style.display = "block";
        boxes.descricao.style.display = "block";
        boxes.foto.style.display = "block";
        descricao.required = true;
        return;
    }

    if (valor === "Reclame Aqui") {
        boxes.retorno.style.display = "block";
        boxes.descricao.style.display = "block";
        descricao.required = true;
        return;
    }

    if (valor === "Outros") {
        boxes.descricao.style.display = "block";
        descricao.required = true;
        return;
    }

    boxes.descricao.style.display = "block";
    descricao.required = true;
}

function configurarDataMinima() {
    const hoje = new Date();
    const yyyy = hoje.getFullYear();
    const mm = String(hoje.getMonth() + 1).padStart(2, "0");
    const dd = String(hoje.getDate()).padStart(2, "0");
    dataAgendamento.min = `${yyyy}-${mm}-${dd}`;
}

function validarDiaUtil() {
    if (!dataAgendamento.value) {
        return;
    }

    const data = new Date(`${dataAgendamento.value}T00:00:00`);
    const diaSemana = data.getDay();

    if (diaSemana === 0 || diaSemana === 6) {
        alert("Escolha uma data de segunda a sexta-feira.");
        dataAgendamento.value = "";
    }
}

function controlarMelhorContato() {
    if (!desejaRetorno) {
        return;
    }

    melhorContatoBox.style.display = desejaRetorno.value === "Sim" ? "flex" : "none";
}

servico.addEventListener("change", atualizarFormulario);
dataAgendamento.addEventListener("change", validarDiaUtil);
desejaRetorno.addEventListener("change", controlarMelhorContato);

configurarDataMinima();
controlarMelhorContato();
