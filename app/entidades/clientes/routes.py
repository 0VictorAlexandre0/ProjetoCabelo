from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.entidades.clientes.model import Clientes
from flask_login import login_required
from app.entidades.agendamentos.model import Agendamentos
import re


clientes = Blueprint("clientes", __name__)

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

@clientes.route("/clientes")
@login_required
def listar_clientes():
    busca = request.args.get("busca", "").strip()
    erro = request.args.get("erro")

    consulta = Clientes.query

    if busca:
        consulta = consulta.filter(
            Clientes.nome.ilike(f"%{busca}%")
        )
    
    clientes = consulta.order_by(Clientes.nome).all()
    
    return render_template(
        "clientes/index.html",
        clientes = clientes,
        busca=busca,
        erro=erro
    )

@clientes.route("/clientes/novo", methods=["GET", "POST"])
@login_required
def novo_cliente():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()
        email = request.form.get("email", "").strip()

        if not nome:
            return render_template(
                "clientes/novo.html",
                erro="O nome do cliente é obrigatório.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(nome) > 100:
            return render_template(
                "clientes/novo.html",
                erro="O nome deve ter no máximo 100 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not validar_texto(nome):
            return render_template(
                "clientes/novo.html",
                erro="O nome contém caracteres inválidos.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not telefone:
            return render_template(
                "clientes/novo.html",
                erro="O telefone do cliente é obrigatório.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(telefone) > 20:
            return render_template(
                "clientes/novo.html",
                erro="O telefone deve ter no máximo 20 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not re.fullmatch(r"[0-9()+\-\s]+", telefone):
            return render_template(
                "clientes/novo.html",
                erro="O telefone contém caracteres inválidos.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        quantidade_digitos = len(re.sub(r"\D", "", telefone))

        if quantidade_digitos < 10:
            return render_template(
                "clientes/novo.html",
                erro="O telefone deve conter pelo menos 10 números.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(email) > 100:
            return render_template(
                "clientes/novo.html",
                erro="O e-mail deve ter no máximo 100 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return render_template(
                "clientes/novo.html",
                erro="Informe um e-mail válido.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        cliente = Clientes(
            nome = nome,
            telefone = telefone,
            email = email
        )

        db.session.add(cliente)
        db.session.commit()

        return redirect(url_for("clientes.listar_clientes"))
    
    return render_template("clientes/novo.html")


@clientes.route("/clientes/editar/<int:id>", methods= ["GET", "POST"])
@login_required
def editar_cliente(id):
    cliente = Clientes.query.get_or_404(id)

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()
        email = request.form.get("email", "").strip()

        if not nome:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O nome do cliente é obrigatório.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(nome) > 100:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O nome deve ter no máximo 100 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not validar_texto(nome):
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O nome contém caracteres inválidos.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not telefone:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O telefone do cliente é obrigatório.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(telefone) > 20:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O telefone deve ter no máximo 20 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if not re.fullmatch(r"[0-9()+\-\s]+", telefone):
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O telefone contém caracteres inválidos.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        quantidade_digitos = len(re.sub(r"\D", "", telefone))

        if quantidade_digitos < 10:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O telefone deve conter pelo menos 10 números.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if len(email) > 100:
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="O e-mail deve ter no máximo 100 caracteres.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return render_template(
                "clientes/editar.html",
                cliente=cliente,
                erro="Informe um e-mail válido.",
                nome=nome,
                telefone=telefone,
                email=email
            ), 400

        cliente.nome = nome
        cliente.telefone = telefone
        cliente.email = email

        db.session.commit()

        return redirect(url_for("clientes.listar_clientes"))
    
    return render_template("clientes/editar.html", cliente=cliente)


@clientes.route("/clientes/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_cliente(id):
    cliente = Clientes.query.get_or_404(id)

    agendamentos = Agendamentos.query.filter_by(
        clientes_id=cliente.id
    ).first()

    if agendamentos:
        return redirect(
            url_for(
                "clientes.listar_clientes",
                erro="Não é possível excluir este cliente, pois ele possui agendamentos vinculados."
            )
        )

    db.session.delete(cliente)
    db.session.commit()

    return redirect(url_for("clientes.listar_clientes"))