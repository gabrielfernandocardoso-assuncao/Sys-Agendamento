from sistema import db, login_manager
from datetime import datetime

# Classe usada para informar em qual modelo vai utilizar para fazer login do usuario
from flask_login import UserMixin

# recuperando o usuario
@login_manager.user_loader
def load_user(user_id):

    return Usuario.query.get(user_id)

class Usuario(db.Model, UserMixin): # essa tabela vai ter o login
    id = db.Column(db.Integer, primary_key = True) 
    nome = db.Column(db.String, nullable = True)
    sobrenome = db.Column(db.String, nullable = True)
    email = db.Column(db.String, nullable = True, unique = True)
    senha = db.Column(db.String, nullable = True)
    meus_agendamentos = db.relationship('Agendamento', backref='usuario_dono', cascade="all, delete-orphan", lazy=True)

# tabela sala
class Sala(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    nome = db.Column(db.String, nullable = True)
    tamanho = db.Column(db.Integer, nullable = True)
    agendamentos_da_sala = db.relationship('Agendamento', backref='sala_agendada', cascade="all, delete-orphan", lazy=True)
    

# tabela agendamento
class Agendamento(db.Model):
    id = db.Column(db.Integer, primary_key = True) 
    nome = db.Column(db.String, nullable = True)
    inicio_dia = db.Column(db.Date, nullable = True)
    inicio_hora = db.Column(db.Time, nullable = True)
    fim_dia = db.Column(db.Date, nullable = True)
    fim_hora = db.Column(db.Time, nullable = True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    id_sala = db.Column(db.Integer, db.ForeignKey('sala.id'))
