from flask import Blueprint, request, render_template, redirect, url_for
from app.entidades.clientes.model import Clientes
from app.entidades.administrador.model import Administrador
from app.entidades.profissionais.model import Profissionais
from app.entidades.servicos.model import Servicos
from app.entidades.agendamentos.model import Agendamentos, StatusAgendamento
from app.autenticacao.seguranca import verificar_hash_senha
from flask_login import login_user, login_required, logout_user
from datetime import date, datetime


autenticacao = Blueprint("autenticacao", __name__)


@autenticacao.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        senha = request.form.get("senha")

        administrador = Administrador.query.filter_by(email=email).first()

        if not administrador:
            return render_template(
                "login.html",
                erro="Administrador não encontrado",
                email=email
            )

        if verificar_hash_senha(senha, administrador.senha):
            login_user(administrador)
            return redirect(url_for("autenticacao.dashboard"))

        return render_template(
            "login.html",
            erro="Senha incorreta",
            email=email
        )

    return render_template("login.html")


@autenticacao.route("/dashboard")
@login_required
def dashboard():

    total_clientes = Clientes.query.count()
    total_profissionais = Profissionais.query.count()
    total_servicos = Servicos.query.count()
    total_agendamentos = Agendamentos.query.count()
    hora_atual = datetime.now().time()

    agendamentos_hoje = Agendamentos.query.filter_by(
        data=date.today(),
        status=StatusAgendamento.AGENDADO
    ).count()

    lista_agendamentos_hoje = Agendamentos.query.filter_by(
        data=date.today(),
        status=StatusAgendamento.AGENDADO
    ).join(
        Clientes, Agendamentos.clientes_id == Clientes.id
    ).join(
        Profissionais, Agendamentos.profissionais_id == Profissionais.id
    ).join(
        Servicos, Agendamentos.servicos_id == Servicos.id
    ).order_by(
        Agendamentos.hora
    ).all()

    print("ARQUIVO EM EXECUÇÃO:", __file__)

    return render_template(
        "dashboard/index.html",
        total_clientes=total_clientes,
        total_profissionais=total_profissionais,
        total_servicos=total_servicos,
        total_agendamentos=total_agendamentos,
        agendamentos_hoje=agendamentos_hoje,
        lista_agendamentos_hoje=lista_agendamentos_hoje,
        hora_atual = hora_atual
    )


@autenticacao.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    return render_template("autenticacao/logout.html")