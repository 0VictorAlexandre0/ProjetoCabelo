import re

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required

from app import db
from app.entidades.profissionais.model import Profissionais
from app.entidades.servicos.model import Servicos
from app.entidades.agendamentos.model import Agendamentos


profissionais = Blueprint("profissionais", __name__)


def validar_texto(texto, permitir_barra=False):
    caracteres_permitidos = " '-()."

    if permitir_barra:
        caracteres_permitidos += "/"

    return (
        bool(texto)
        and any(caractere.isalpha() for caractere in texto)
        and all(
            caractere.isalpha() or caractere in caracteres_permitidos
            for caractere in texto
        )
    )


def validar_dados_profissional(dados):
    nome = dados.get("nome", "").strip()
    especialidade = dados.get("especialidade", "").strip()
    telefone = dados.get("telefone", "").strip()

    if not nome:
        return None, "O nome do profissional é obrigatório."

    if len(nome) > 100:
        return None, "O nome deve ter no máximo 100 caracteres."

    if not validar_texto(nome):
        return None, "O nome contém caracteres inválidos."

    if not especialidade:
        return None, "A especialidade do profissional é obrigatória."

    if len(especialidade) > 100:
        return None, "A especialidade deve ter no máximo 100 caracteres."

    if not validar_texto(especialidade, permitir_barra=True):
        return None, "A especialidade contém caracteres inválidos."

    if not telefone:
        return None, "O telefone do profissional é obrigatório."

    if len(telefone) > 20:
        return None, "O telefone deve ter no máximo 20 caracteres."

    if not re.fullmatch(r"[0-9()+\-\s]+", telefone):
        return None, "O telefone contém caracteres inválidos."

    quantidade_digitos = len(re.sub(r"\D", "", telefone))

    if quantidade_digitos < 10:
        return None, "O telefone deve conter pelo menos 10 números."

    return {
        "nome": nome,
        "especialidade": especialidade,
        "telefone": telefone
    }, None


def obter_servicos_selecionados(ids_servicos):
    try:
        ids_servicos = {
            int(id_servico)
            for id_servico in ids_servicos
        }
    except (ValueError, TypeError):
        return None

    if not ids_servicos or any(id_servico <= 0 for id_servico in ids_servicos):
        return None

    servicos = Servicos.query.filter(
        Servicos.id.in_(ids_servicos)
    ).all()

    if len(servicos) != len(ids_servicos):
        return None

    return servicos


@profissionais.route("/profissionais")
@login_required
def listar_profissionais():
    busca = request.args.get("busca", "").strip()
    erro = request.args.get("erro")

    consulta = Profissionais.query

    if busca:
        consulta = consulta.filter(
            Profissionais.nome.ilike(f"%{busca}%")
        )

    lista_profissionais = (
        consulta
        .order_by(Profissionais.nome)
        .all()
    )

    return render_template(
        "profissionais/index.html",
        profissionais=lista_profissionais,
        busca=busca,
        erro=erro
    )


@profissionais.route("/profissionais/novo", methods=["GET", "POST"])
@login_required
def novo_profissional():
    lista_servicos = Servicos.query.order_by(Servicos.nome).all()

    if request.method == "POST":
        dados, erro = validar_dados_profissional(request.form)

        if erro:
            return render_template(
                "profissionais/novo.html",
                servicos=lista_servicos,
                erro=erro,
                dados=request.form
            ), 400

        servicos_selecionados = obter_servicos_selecionados(
            request.form.getlist("servicos")
        )

        if not servicos_selecionados:
            return render_template(
                "profissionais/novo.html",
                servicos=lista_servicos,
                erro="Selecione pelo menos um serviço válido.",
                dados=request.form
            ), 400

        profissional = Profissionais(
            nome=dados["nome"],
            especialidade=dados["especialidade"],
            telefone=dados["telefone"],
            servicos=servicos_selecionados
        )

        db.session.add(profissional)
        db.session.commit()

        return redirect(
            url_for("profissionais.listar_profissionais")
        )

    return render_template(
        "profissionais/novo.html",
        servicos=lista_servicos
    )


@profissionais.route("/profissionais/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_profissional(id):
    profissional = Profissionais.query.get_or_404(id)

    lista_servicos = Servicos.query.order_by(Servicos.nome).all()

    if request.method == "POST":
        dados, erro = validar_dados_profissional(request.form)

        if erro:
            return render_template(
                "profissionais/editar.html",
                profissional=profissional,
                servicos=lista_servicos,
                erro=erro,
                dados=request.form
            ), 400

        servicos_selecionados = obter_servicos_selecionados(
            request.form.getlist("servicos")
        )

        if not servicos_selecionados:
            return render_template(
                "profissionais/editar.html",
                profissional=profissional,
                servicos=lista_servicos,
                erro="Selecione pelo menos um serviço válido.",
                dados=request.form
            ), 400

        profissional.nome = dados["nome"]
        profissional.especialidade = dados["especialidade"]
        profissional.telefone = dados["telefone"]
        profissional.servicos = servicos_selecionados

        db.session.commit()

        return redirect(
            url_for("profissionais.listar_profissionais")
        )

    return render_template(
        "profissionais/editar.html",
        profissional=profissional,
        servicos=lista_servicos
    )


@profissionais.route("/profissionais/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_profissional(id):
    profissional = Profissionais.query.get_or_404(id)

    agendamento = Agendamentos.query.filter_by(
        profissionais_id=profissional.id
    ).first()

    if agendamento:
        return redirect(
            url_for(
                "profissionais.listar_profissionais",
                erro="Não é possível excluir este profissional, pois ele possui agendamentos vinculados."
            )
        )

    db.session.delete(profissional)
    db.session.commit()

    return redirect(
        url_for("profissionais.listar_profissionais")
    )
