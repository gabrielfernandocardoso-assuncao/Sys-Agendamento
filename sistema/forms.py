# importando a classe do pacote
from flask_wtf import FlaskForm

# importando o tipo de campo e os validators
from wtforms import StringField, EmailField, PasswordField, SubmitField, PasswordField, IntegerField, SelectField, DateField, TimeField

# importando os campos de arquivo
from flask_wtf.file import FileField, FileAllowed

# importando os validators
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError

# importando as tabelas e o db
from sistema import db, bcrypt, app
from sistema.models import Usuario, Agendamento, Sala # importar as tabelas do models

# biblioteca usada pra salvar arquivo 
import os

# segurança no bd
from werkzeug.utils import secure_filename

# usando operadores logicos do sqlalchemy
from sqlalchemy import and_

# formulario de cadastro
class CadastroForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired()])
    sobrenome = StringField('Sobrenome', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    confirmacao_senha = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('senha')])
    btnsubmit = SubmitField('Salvar')

    # criando o validador
    def validate_email(self, email):
        if Usuario.query.filter_by(email=email.data).first(): # busca na tabela usuario, na coluna email, o email enviado
            return ValidationError('Usuario já cadastrado com esse Email!!') # resposta do erro

    # criando o save
    def save(self):
        # criptografando a senha
        senha = bcrypt.generate_password_hash(self.senha.data.encode('utf-8'))

        # criando o usuario
        usuario = Usuario(
            nome = self.nome.data,
            sobrenome = self.sobrenome.data,
            email = self.email.data,
            senha = senha
        )

        # salvando
        db.session.add(usuario)
        db.session.commit()

        # retorno o usuario para fazer login
        return usuario
    
# formulario de login
class LoginForm(FlaskForm):
    email = EmailField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    btnsubmit = SubmitField('Enviar')

    # função de logar
    def login(self):
        # recupera o usuario
        user = Usuario.query.filter_by(email=self.email.data).first()

        # verificando a senha
        if user:
            if bcrypt.check_password_hash(user.senha, self.senha.data.encode('utf-8')):
                # retorna o usuario
                return user
            else:
                raise Exception("Senha incorreta!!")
        else:
            return None
        
# formulario para cadastrar uma sala
class SalaForm(FlaskForm):
    nome = StringField('Nome da Sala', validators=[DataRequired()])
    tamanho = SelectField('Sala para quantos', choices=['2', '4', '6', '8', '10'], validators=[DataRequired()])

    # função para verificar se tem data disponivel ou não
    # função save
    def save(self):
        nova_sala = Sala(
            nome = self.nome.data,
            tamanho = self.tamanho.data
        )

        db.session.add(nova_sala)
        db.session.commit()

# formulario para agendar uma sala
class AgendamentoForm(FlaskForm):
    nome = StringField('Nome do agendamento', validators=[DataRequired()])
    id_usuario = SelectField('Responsável', coerce=int, validators=[DataRequired()]) # definindo campo de escolha
    id_sala = SelectField('Qual sala', coerce=int, validators=[DataRequired()]) # definindo campo de escolha
    inicio = DateField('Escolha o dia')
    inicio_hora = TimeField('Informe o Horario')
    fim_dia = DateField('Escolha o dia')
    fim_hora = TimeField('Informe o Horario')

    # função de verificar se tem horario disponivel
    def tem_horario(self):
        # fazendo uma query com filtro
        conflito = db.session.query(Agendamento).filter(
            Agendamento.id_sala == self.id_sala.data,
            Agendamento.inicio_dia == self.inicio.data, 
            
            Agendamento.inicio_hora < self.fim_hora.data,
            Agendamento.fim_hora > self.inicio_hora.data
        ).first() 
        
        # verificando se existe conflito
        if conflito:
            return False # existe uma ocupação
        
        return True # não existe ocupação

    # função save
    def save(self):
        novo_agendamento = Agendamento(
            nome=self.nome.data,
            id_usuario=self.id_usuario.data,  # Corrigido de 'usuarios' para 'id_usuario'
            id_sala=self.id_sala.data,        # Corrigido de 'salas' para 'id_sala'
            inicio_dia=self.inicio.data,      # Corrigido de 'inicio' para 'inicio_dia' conforme erro do SQLite anterior
            inicio_hora=self.inicio_hora.data,
            fim_dia=self.fim_dia.data,
            fim_hora=self.fim_hora.data
        )
         
        db.session.add(novo_agendamento)
        db.session.commit()