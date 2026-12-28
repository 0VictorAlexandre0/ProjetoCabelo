const formulario = document.querySelector("form");

const nome = document.getElementById("nome");
const telefone = document.getElementById("telefone");
const email = document.getElementById("email");

function mostrarErro(campo, mensagem) {
    const erro = document.getElementById(`erro-${campo}`);
    erro.textContent = mensagem;
}

function limparErro(campo) {
    const erro = document.getElementById(`erro-${campo}`);
    erro.textContent = "";
}

telefone.addEventListener("input", function () {
    const digitos = this.value.replace(/\D/g, "");

    if (digitos.length > 11) {
        let quantidade = 0;

        this.value = [...this.value].filter(caractere => {
            if (/\d/.test(caractere)) {
                quantidade++;
                return quantidade <= 11;
            }

            return true;
        }).join("");
    }
});

formulario.addEventListener("submit", function (event) {

    event.preventDefault();

    limparErro("nome");
    limparErro("telefone");
    limparErro("email");

    let formularioValido = true;


    if (nome.value.trim() === "") {
        mostrarErro("nome", "O nome do cliente é obrigatório.");
        formularioValido = false;
    }

    if (nome.value.trim().length > 100) {
        mostrarErro("nome", "O nome deve ter no máximo 100 caracteres.");
        formularioValido = false;
    }


    if (telefone.value.trim() === "") {
        mostrarErro("telefone", "O telefone do cliente é obrigatório.");
        formularioValido = false;

    } else if (!/^[0-9()\-\s]+$/.test(telefone.value.trim())) {
        mostrarErro("telefone", "O telefone contém caracteres inválidos.");
        formularioValido = false;

    } else {
        const quantidadeDigitos = telefone.value.replace(/\D/g, "").length;

        if (quantidadeDigitos < 10 || quantidadeDigitos > 11) {
            mostrarErro("telefone", "O telefone deve conter 10 ou 11 números.");
            formularioValido = false;
        }
    }


    if (email.value.trim().length > 100) {
        mostrarErro("email", "O e-mail deve ter no máximo 100 caracteres.");
        formularioValido = false;

    } else if (
        email.value.trim() !== "" &&
        !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())
    ) {
        mostrarErro("email", "Informe um e-mail válido.");
        formularioValido = false;
    }


    if (formularioValido) {
        formulario.submit();
    }

});