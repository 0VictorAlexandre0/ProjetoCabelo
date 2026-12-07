
document.addEventListener("DOMContentLoaded", function () {
    const formulario = document.querySelector("form");
    const campoData = document.getElementById("data");
    const campoHora = document.getElementById("hora");
    const mensagemData = document.getElementById("mensagem-data");
    const mensagemHora = document.getElementById("mensagem-hora");
    const campoServico = document.getElementById("servicos_id");
    const campoProfissional = document.getElementById("profissionais_id");

    if (!formulario || !campoData || !campoHora) return;

    function atualizarHorarios() {
        const horarioAtual = campoHora.value;
        const opcaoSelecionada = campoServico.selectedOptions[0];

        if (!opcaoSelecionada || !opcaoSelecionada.dataset.duracao) {
            campoHora.innerHTML =
                '<option value="">Selecione um serviço primeiro</option>';
            return;
        }

        const duracao = Number(opcaoSelecionada.dataset.duracao);

        const abertura = 8 * 60;
        const fechamento = 19 * 60;

        const ultimoHorario = fechamento - duracao;

        campoHora.innerHTML =
            '<option value="">Selecione um horário</option>';

        for (let minutos = abertura; minutos <= ultimoHorario; minutos += 5) {
            const hora = String(Math.floor(minutos / 60)).padStart(2, "0");
            const minuto = String(minutos % 60).padStart(2, "0");

            const horario = `${hora}:${minuto}`;

            const opcao = document.createElement("option");
            opcao.value = horario;
            opcao.textContent = horario;

            if (horario === horarioAtual) {
                opcao.selected = true;
            }

            campoHora.appendChild(opcao);
        }

        if (horarioAtual && campoHora.value !== horarioAtual) {
            campoHora.value = "";
        }
    }

    if (campoServico && campoProfissional) {
        const profissionalAtual = campoProfissional.value;

        async function carregarProfissionais(preservarAtual = false) {
            const servicoId = campoServico.value;

            campoProfissional.innerHTML =
                '<option value="">Selecione um profissional</option>';
            campoProfissional.disabled = true;

            if (!servicoId) return;

            try {
                const resposta = await fetch(
                    `/agendamentos/profissionais/${servicoId}`
                );

                if (!resposta.ok) {
                    throw new Error("Erro ao buscar profissionais.");
                }

                const profissionais = await resposta.json();

                profissionais.forEach(function (profissional) {
                    const opcao = document.createElement("option");
                    opcao.value = profissional.id;
                    opcao.textContent = profissional.nome;

                    if (
                        preservarAtual &&
                        profissional.id == profissionalAtual
                    ) {
                        opcao.selected = true;
                    }

                    campoProfissional.appendChild(opcao);
                });

                campoProfissional.disabled = false;

            } catch (erro) {
                console.error(erro);
            }
        }

        campoServico.addEventListener("change", function () {
            carregarProfissionais(false);
            atualizarHorarios();
        });

        if (campoServico.value) {
            carregarProfissionais(true);
            atualizarHorarios();
        }
    }

    function validarAgendamento() {
        if (campoData.closest("fieldset")?.disabled) return true;

        const agora = new Date();
        const hoje = new Date();
        hoje.setHours(0, 0, 0, 0);

        mensagemData.textContent = "";
        mensagemHora.textContent = "";

        if (!campoData.value) return true;

        const dataSelecionada = new Date(campoData.value + "T00:00:00");

        if (dataSelecionada < hoje) {
            mensagemData.textContent =
                "Não é permitido selecionar uma data passada.";
            return false;
        }

        if (
            dataSelecionada.getTime() === hoje.getTime() &&
            campoHora.value
        ) {
            const [hora, minuto] = campoHora.value.split(":").map(Number);
            const horarioSelecionado = new Date();

            horarioSelecionado.setHours(hora, minuto, 0, 0);

            if (horarioSelecionado <= agora) {
                mensagemHora.textContent =
                    "Não é permitido selecionar um horário que já passou.";
                return false;
            }
        }

        return true;
    }

    campoData.addEventListener("change", validarAgendamento);
    campoHora.addEventListener("change", validarAgendamento);

    formulario.addEventListener("submit", function (evento) {
        if (!validarAgendamento()) {
            evento.preventDefault();
        }
    });
});
