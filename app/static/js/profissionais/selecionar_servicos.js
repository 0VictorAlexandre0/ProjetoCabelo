document.addEventListener("DOMContentLoaded", function () {
    const campoPesquisa = document.getElementById("pesquisar-servico");
    const telefone = document.getElementById("telefone");
    const itensServicos = document.querySelectorAll(".item-servico");
    const checkboxes = document.querySelectorAll(
        'input[name="servicos"]'
    );
    const quantidade = document.getElementById("quantidade-servicos");
    const selecionados = document.getElementById("servicos-selecionados");
    const formulario = document.querySelector("form");

    function normalizarTexto(texto) {
        return texto
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "");
    }

    function pesquisarServicos() {
        if (!campoPesquisa) {
            return;
        }

        const pesquisa = normalizarTexto(campoPesquisa.value);

        itensServicos.forEach(function (item) {
            const nome = normalizarTexto(
                item.querySelector("label").textContent
            );

            item.style.display = nome.includes(pesquisa) ? "" : "none";
        });
    }

    function atualizarSelecionados() {
        if (!quantidade || !selecionados) {
            return;
        }

        const servicosMarcados = Array.from(checkboxes).filter(
            checkbox => checkbox.checked
        );

        quantidade.textContent = servicosMarcados.length;
        selecionados.innerHTML = "";

        servicosMarcados.forEach(function (checkbox) {
            const label = document.querySelector(
                `label[for="${checkbox.id}"]`
            );

            if (!label) {
                return;
            }

            const etiqueta = document.createElement("span");

            etiqueta.className = "etiqueta-servico";
            etiqueta.textContent = label.textContent.trim();

            selecionados.appendChild(etiqueta);
        });

        if (checkboxes.length > 0) {
            checkboxes[0].setCustomValidity(
                servicosMarcados.length === 0
                    ? "Selecione pelo menos um serviço."
                    : ""
            );
        }
    }

    function limitarDigitosTelefone() {
        if (!telefone) {
            return;
        }

        const digitos = telefone.value.replace(/\D/g, "");

        if (digitos.length > 11) {
            let quantidade = 0;

            telefone.value = [...telefone.value].filter(caractere => {
                if (/\d/.test(caractere)) {
                    quantidade++;
                    return quantidade <= 11;
                }

                return true;
            }).join("");
        }
    }

    function validarTelefone(evento) {
        if (!telefone) {
            return;
        }

        const valor = telefone.value.trim();

        if (valor === "") {
            telefone.setCustomValidity(
                "O telefone do profissional é obrigatório."
            );
        } else if (!/^[0-9()\-\s]+$/.test(valor)) {
            telefone.setCustomValidity(
                "O telefone contém caracteres inválidos."
            );
        } else {
            const quantidadeDigitos = valor.replace(/\D/g, "").length;

            if (quantidadeDigitos < 10 || quantidadeDigitos > 11) {
                telefone.setCustomValidity(
                    "O telefone deve conter 10 ou 11 números."
                );
            } else {
                telefone.setCustomValidity("");
            }
        }

        if (!telefone.checkValidity()) {
            evento.preventDefault();
            telefone.reportValidity();
        }
    }

    if (campoPesquisa) {
        campoPesquisa.addEventListener("input", pesquisarServicos);
    }

    if (telefone) {
        telefone.addEventListener("input", function () {
            limitarDigitosTelefone();
            telefone.setCustomValidity("");
        });
    }

    if (formulario) {
        formulario.addEventListener("submit", validarTelefone);
    }

    checkboxes.forEach(function (checkbox) {
        checkbox.addEventListener("change", atualizarSelecionados);
    });

    atualizarSelecionados();
});
