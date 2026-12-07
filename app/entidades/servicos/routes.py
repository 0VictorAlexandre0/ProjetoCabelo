
import re
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required

from app import db
from app.entidades.servicos.model import Servicos
from app.entidades.agendamentos.model import Agendamentos


servicos = Blueprint("servicos", __name__)


def validar_texto(texto):
    caracteres_permitidos = " '-()."

    return (
        bool(texto)
        and any(caractere.isalpha() for caractere in texto)
        and all(
            caractere.isalpha() or caractere in caracteres_permitidos
            for caractere in texto
        )
    )


def validar_dados_servico(dados):
    nome = dados.get("nome", "").strip()
    duracao = dados.get("duracao", "").strip()
    preco = dados.get("preco", "").strip()

    if not nome:
        return None, "O nome do serviço é obrigatório."

    if len(nome) > 100:
        return None, "O nome deve ter no máximo 100 caracteres."

    if not validar_texto(nome):
        return None, "O nome contém caracteres inválidos."

    if not duracao:
        return None, "A duração do serviço é obrigatória."

    if not re.fullmatch(r"[0-9]+", duracao):
        return None, "A duração deve ser um número inteiro."

    duracao = int(duracao)

    if duracao <= 0:
        return None, "A duração deve ser maior que zero."

    if not preco:
        return None, "O preço do serviço é obrigatório."

    if not re.fullmatch(r"[0-9]+([.,][0-9]{1,2})?", preco):
        return None, "Informe um preço válido, com no máximo duas casas decimais."

    try:
        preco = Decimal(preco.replace(",", "."))
    except InvalidOperation:
        return None, "Informe um preço válido."

    if preco <= 0:
        return None, "O preço deve ser maior que zero."

    if preco > Decimal("99999999.99"):
        return None, "O preço ultrapassa o limite permitido."

    return {
        "nome": nome,
        "duracao": duracao,
        "preco": preco
    }, None


@servicos.route("/servicos")
@login_required
def listar_servicos():
    busca = request.args.get("busca", "").strip()
    erro = request.args.get("erro")

    consulta = Servicos.query

    if busca:
        consulta = consulta.filter(
            Servicos.nome.ilike(f"%{busca}%")
        )

    lista_servicos = consulta.order_by(Servicos.nome).all()

    return render_template(
        "servicos/index.html",
        servicos=lista_servicos,
        busca=busca,
        erro=erro
    )


@servicos.route("/servicos/novo", methods=["GET", "POST"])
@login_required
def novo_servico():
    if request.method == "POST":
        dados, erro = validar_dados_servico(request.form)

        if erro:
            return render_template(
                "servicos/novo.html",
                erro=erro,
                dados=request.form
            ), 400

        servico = Servicos(
            nome=dados["nome"],
            duracao=dados["duracao"],
            preco=dados["preco"]
        )

        db.session.add(servico)
        db.session.commit()

        return redirect(url_for("servicos.listar_servicos"))

    return render_template("servicos/novo.html")


@servicos.route("/servicos/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_servico(id):
    servico = Servicos.query.get_or_404(id)

    if request.method == "POST":
        dados, erro = validar_dados_servico(request.form)

        if erro:
            return render_template(
                "servicos/editar.html",
                servico=servico,
                erro=erro,
                dados=request.form
            ), 400

        servico.nome = dados["nome"]
        servico.duracao = dados["duracao"]
        servico.preco = dados["preco"]

        db.session.commit()

        return redirect(url_for("servicos.listar_servicos"))

    return render_template(
        "servicos/editar.html",
        servico=servico
    )


@servicos.route("/servicos/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_servico(id):
    servico = Servicos.query.get_or_404(id)

    agendamento = Agendamentos.query.filter_by(
        servicos_id=servico.id
    ).first()

    if agendamento:
        return redirect(
            url_for(
                "servicos.listar_servicos",
                erro="Não é possível excluir este serviço, pois ele possui agendamentos vinculados."
            )
        )

    db.session.delete(servico)
    db.session.commit()

    return redirect(url_for("servicos.listar_servicos"))
