
document.addEventListener("DOMContentLoaded", function () {
    const campoPesquisa = document.getElementById("pesquisar-servico");
    const itensServicos = document.querySelectorAll(".item-servico");
    const checkboxes = document.querySelectorAll(
        'input[name="servicos"]'
    );
    const quantidade = document.getElementById("quantidade-servicos");
    const selecionados = document.getElementById("servicos-selecionados");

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

    if (campoPesquisa) {
        campoPesquisa.addEventListener("input", pesquisarServicos);
    }

    checkboxes.forEach(function (checkbox) {
        checkbox.addEventListener("change", atualizarSelecionados);
    });

    atualizarSelecionados();
});
