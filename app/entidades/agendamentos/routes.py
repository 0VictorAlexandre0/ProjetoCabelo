import re
from datetime import date, time, datetime, timedelta

from dateutil.relativedelta import relativedelta

from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from flask_login import login_required

from app import db
from app.entidades.agendamentos.model import Agendamentos, StatusAgendamento
from app.entidades.clientes.model import Clientes
from app.entidades.profissionais.model import Profissionais
from app.entidades.servicos.model import Servicos


agendamentos = Blueprint("agendamentos", __name__)


def validar_horario(
    profissional_id,
    cliente_id,
    data_agendamento,
    hora_agendamento,
    duracao,
    status_agendamento,
    agendamento_id=None
):
    inicio_novo = datetime.combine(data_agendamento, hora_agendamento)
    fim_novo = inicio_novo + timedelta(minutes=duracao)

    abertura = datetime.combine(data_agendamento, time(8, 0))
    fechamento = datetime.combine(data_agendamento, time(19, 0))

    if inicio_novo < abertura or fim_novo > fechamento:
        return "O agendamento deve ocorrer entre 08:00 e 19:00."

    if status_agendamento == StatusAgendamento.CANCELADO:
        return None

    agendamentos_existentes = (
        db.session.query(Agendamentos, Servicos.duracao)
        .join(Servicos, Agendamentos.servicos_id == Servicos.id)
        .filter(
            Agendamentos.data == data_agendamento,
            Agendamentos.status != StatusAgendamento.CANCELADO
        )
    )

    if agendamento_id is not None:
        agendamentos_existentes = agendamentos_existentes.filter(
            Agendamentos.id != agendamento_id
        )

    for agendamento_existente, duracao_existente in agendamentos_existentes.all():

        inicio_existente = datetime.combine(
            agendamento_existente.data,
            agendamento_existente.hora
        )

        fim_existente = inicio_existente + timedelta(
            minutes=duracao_existente
        )

        conflito = (
            inicio_novo < fim_existente
            and fim_novo > inicio_existente
        )

        if conflito and agendamento_existente.profissionais_id == profissional_id:
            return "O profissional já possui um agendamento nesse horário."

        if conflito and agendamento_existente.clientes_id == cliente_id:
            return "O cliente já possui um agendamento nesse horário."

    return None


@agendamentos.route("/agendamentos/profissionais/<int:servico_id>")
@login_required
def profissionais_por_servico(servico_id):
    profissionais = (
        Profissionais.query
        .join(Profissionais.servicos)
        .filter(Servicos.id == servico_id)
        .order_by(Profissionais.nome)
        .all()
    )

    return jsonify([
        {
            "id": profissional.id,
            "nome": profissional.nome
        }
        for profissional in profissionais
    ])


@agendamentos.route("/agendamentos")
@login_required
def listar_agendamentos():
    busca = request.args.get("busca", "").strip()
    telefone_busca = re.sub(r"\D", "", busca)

    consulta = (
        db.session.query(
            Agendamentos,
            Clientes.nome,
            Clientes.telefone,
            Profissionais.nome,
            Servicos.nome
        )
        .join(Clientes, Agendamentos.clientes_id == Clientes.id)
        .join(Profissionais, Agendamentos.profissionais_id == Profissionais.id)
        .join(Servicos, Agendamentos.servicos_id == Servicos.id)
    )

    if busca:
        filtros = [
            Clientes.nome.ilike(f"%{busca}%")
        ]

        if telefone_busca:
            telefone_sem_formatacao = db.func.regexp_replace(
                Clientes.telefone,
                '[^0-9]',
                '',
                'g'
            )

            filtros.append(
                telefone_sem_formatacao.ilike(f"%{telefone_busca}%")
            )

        consulta = consulta.filter(db.or_(*filtros))

    lista = (
        consulta
        .order_by(Agendamentos.data, Agendamentos.hora)
        .all()
    )

    return render_template(
        "agendamentos/index.html",
        agendamentos=lista,
        busca=busca
    )


@agendamentos.route("/agendamentos/novo", methods=["GET", "POST"])
@login_required
def novo_agendamento():

    clientes = Clientes.query.order_by(Clientes.nome).all()
    data_maxima = date.today() + relativedelta(months=6)
    servicos = Servicos.query.order_by(Servicos.nome).all()

    formulario = {}

    def exibir_formulario(erro=None):
        servico_id = formulario.get("servicos_id")

        profissionais = []

        try:
            servico_id = int(servico_id) if servico_id else None
        except (ValueError, TypeError):
            servico_id = None

        if servico_id:
            profissionais = (
                Profissionais.query
                .join(Profissionais.servicos)
                .filter(Servicos.id == servico_id)
                .order_by(Profissionais.nome)
                .all()
            )

        return render_template(
            "agendamentos/novo.html",
            clientes=clientes,
            profissionais=profissionais,
            servicos=servicos,
            status_agendamentos=StatusAgendamento,
            hoje=date.today().isoformat(),
            data_maxima=data_maxima.isoformat(),
            formulario=formulario,
            erro=erro
        )

    if request.method == "POST":

        formulario = {
            "clientes_id": request.form.get("clientes_id", ""),
            "profissionais_id": request.form.get("profissionais_id", ""),
            "servicos_id": request.form.get("servicos_id", ""),
            "data": request.form.get("data", ""),
            "hora": request.form.get("hora", ""),
            "status": request.form.get("status", "")
        }

        cliente_id = request.form.get("clientes_id", type=int)
        profissional_id = request.form.get("profissionais_id", type=int)
        servico_id = request.form.get("servicos_id", type=int)

        data_informada = formulario["data"]
        hora_informada = formulario["hora"]
        status_informado = formulario["status"]

        cliente = db.session.get(Clientes, cliente_id)
        profissional = db.session.get(Profissionais, profissional_id)
        servico = db.session.get(Servicos, servico_id)

        try:
            data_agendamento = date.fromisoformat(data_informada)
        except (ValueError, TypeError):
            data_agendamento = None

        try:
            hora_agendamento = time.fromisoformat(hora_informada)
        except (ValueError, TypeError):
            hora_agendamento = None

        status_agendamento = next(
            (
                status for status in StatusAgendamento
                if status.name == status_informado
            ),
            None
        )

        if not cliente or not profissional or not servico:
            return exibir_formulario(
                "Selecione um cliente, profissional e serviço válidos."
            ), 400

        if servico not in profissional.servicos:
            return exibir_formulario(
                "O profissional selecionado não realiza este serviço."
            ), 400

        if not data_agendamento or not hora_agendamento or not status_agendamento:
            return exibir_formulario(
                "Informe uma data, hora e status válidos."
            ), 400

        if data_agendamento < date.today():
            return exibir_formulario(
                "Não é possível agendar em uma data passada."
            ), 400

        if data_agendamento > data_maxima:
            return exibir_formulario(
                "Não é possível agendar com mais de 6 meses de antecedência."
            ), 400

        if datetime.combine(data_agendamento, hora_agendamento) <= datetime.now():
            return exibir_formulario(
                "Não é possível agendar em um horário que já passou."
            ), 400

        erro_horario = validar_horario(
            profissional.id,
            cliente.id,
            data_agendamento,
            hora_agendamento,
            servico.duracao,
            status_agendamento
        )

        if erro_horario:
            return exibir_formulario(erro_horario), 400

        novo = Agendamentos(
            clientes_id=cliente.id,
            profissionais_id=profissional.id,
            servicos_id=servico.id,
            data=data_agendamento,
            hora=hora_agendamento,
            status=status_agendamento
        )

        db.session.add(novo)
        db.session.commit()

        return redirect(
            url_for("agendamentos.listar_agendamentos")
        )

    return exibir_formulario()



@agendamentos.route("/agendamentos/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_agendamento(id):
    agendamento = db.session.get(Agendamentos, id)

    if not agendamento:
        return "Agendamento não encontrado.", 404

    clientes = Clientes.query.order_by(Clientes.nome).all()
    data_maxima = date.today() + relativedelta(months=6)
    servicos = Servicos.query.order_by(Servicos.nome).all()

    formulario = {
        "clientes_id": str(agendamento.clientes_id),
        "profissionais_id": str(agendamento.profissionais_id),
        "servicos_id": str(agendamento.servicos_id),
        "data": agendamento.data.isoformat(),
        "hora": agendamento.hora.strftime("%H:%M"),
        "status": agendamento.status.name
    }

    def exibir_formulario(erro=None, erro_data=None, erro_hora=None):
        profissionais = []

        try:
            servico_id = int(formulario.get("servicos_id", ""))
        except (ValueError, TypeError):
            servico_id = None

        if servico_id and db.session.get(Servicos, servico_id):
            profissionais = (
                Profissionais.query
                .join(Profissionais.servicos)
                .filter(Servicos.id == servico_id)
                .order_by(Profissionais.nome)
                .all()
            )

        return render_template(
            "agendamentos/editar.html",
            agendamento=agendamento,
            clientes=clientes,
            profissionais=profissionais,
            servicos=servicos,
            status_agendamentos=StatusAgendamento,
            hoje=date.today(),
            data_maxima=data_maxima.isoformat(),
            agora=datetime.now().strftime("%H:%M"),
            formulario=formulario,
            erro=erro,
            erro_data=erro_data,
            erro_hora=erro_hora
        )

    if request.method == "POST":

        formulario = {
            "clientes_id": request.form.get("clientes_id", ""),
            "profissionais_id": request.form.get("profissionais_id", ""),
            "servicos_id": request.form.get("servicos_id", ""),
            "data": request.form.get("data", ""),
            "hora": request.form.get("hora", ""),
            "status": request.form.get("status", "")
        }

        status_agendamento = next(
            (
                status for status in StatusAgendamento
                if status.name == formulario["status"]
            ),
            None
        )

        if not status_agendamento:
            return exibir_formulario(
                erro="Informe um status válido."
            ), 400

        if agendamento.data < date.today() or (
            agendamento.data == date.today()
            and datetime.combine(
                agendamento.data,
                agendamento.hora
            ) <= datetime.now()
        ):
            agendamento.status = status_agendamento
            db.session.commit()

            return redirect(
                url_for("agendamentos.listar_agendamentos")
            )

        try:
            cliente_id = int(formulario["clientes_id"])
            profissional_id = int(formulario["profissionais_id"])
            servico_id = int(formulario["servicos_id"])
        except (ValueError, TypeError):
            return exibir_formulario(
                erro="Selecione um cliente, profissional e serviço válidos."
            ), 400

        cliente = db.session.get(Clientes, cliente_id)
        profissional = db.session.get(Profissionais, profissional_id)
        servico = db.session.get(Servicos, servico_id)

        if not cliente or not profissional or not servico:
            return exibir_formulario(
                erro="Selecione um cliente, profissional e serviço válidos."
            ), 400

        if servico not in profissional.servicos:
            return exibir_formulario(
                erro="O profissional selecionado não realiza este serviço."
            ), 400

        try:
            data_agendamento = date.fromisoformat(formulario["data"])
        except (ValueError, TypeError):
            return exibir_formulario(
                erro_data="Informe uma data válida."
            ), 400

        try:
            hora_agendamento = datetime.strptime(
                formulario["hora"], "%H:%M"
            ).time()
        except (ValueError, TypeError):
            return exibir_formulario(
                erro_hora="Informe um horário válido."
            ), 400

        if data_agendamento < date.today():
            return exibir_formulario(
                erro_data="Não é possível alterar o agendamento para uma data passada."
            ), 400

        if data_agendamento > data_maxima:
            return exibir_formulario(
                erro_data="Não é possível alterar o agendamento para uma data com mais de 6 meses de antecedência."
            ), 400

        if datetime.combine(data_agendamento, hora_agendamento) <= datetime.now():
            return exibir_formulario(
                erro_hora="Não é possível alterar o agendamento para um horário que já passou."
            ), 400

        erro_horario = validar_horario(
            profissional.id,
            cliente.id,
            data_agendamento,
            hora_agendamento,
            servico.duracao,
            status_agendamento,
            agendamento.id
        )

        if erro_horario:
            return exibir_formulario(
                erro=erro_horario
            ), 400

        agendamento.clientes_id = cliente.id
        agendamento.profissionais_id = profissional.id
        agendamento.servicos_id = servico.id
        agendamento.data = data_agendamento
        agendamento.hora = hora_agendamento
        agendamento.status = status_agendamento

        db.session.commit()

        return redirect(
            url_for("agendamentos.listar_agendamentos")
        )

    return exibir_formulario()


@agendamentos.route("/agendamentos/excluir/<int:id>", methods=["GET", "POST"])
@login_required
def excluir_agendamento(id):
    agendamento = db.session.get(Agendamentos, id)

    if not agendamento:
        return "Agendamento não encontrado.", 404

    if request.method == "POST":
        db.session.delete(agendamento)
        db.session.commit()

        return redirect(
            url_for("agendamentos.listar_agendamentos")
        )

    cliente = db.session.get(Clientes, agendamento.clientes_id)
    profissional = db.session.get(Profissionais, agendamento.profissionais_id)
    servico = db.session.get(Servicos, agendamento.servicos_id)

    return render_template(
        "agendamentos/excluir.html",
        agendamento=agendamento,
        cliente=cliente,
        profissional=profissional,
        servico=servico
    )
