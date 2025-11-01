"""
Sistema Completo para Plataforma de Doação de Livros - Versão 2.0
Com biblioteca digital integrada e interface melhorada
"""
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import hashlib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json
from collections import defaultdict
import numpy as np
from fpdf import FPDF
import tempfile
import os

# Configuração inicial da página
st.set_page_config(
    page_title="LivroSolidário - Plataforma de Doação de Livros",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configurações de email (substitua com suas próprias configurações)
EMAIL_CONFIG = {
    "sender": "seu_email@gmail.com",
    "password": "sua_senha_de_app",  # Use senha de aplicativo para Gmail
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587
}

# DADOS DOS SITES DE LIVROS GRATUITOS
BIBLIOTECAS_DIGITAIS = {
    "Governamentais e Públicas": [
        {
            "nome": "Portal Domínio Público",
            "descricao": "Biblioteca digital oficial do MEC com milhares de obras em domínio público",
            "url": "http://www.dominiopublico.gov.br/",
            "destaque": "Clássicos da literatura brasileira e portuguesa",
            "categoria": "Governamental",
            "icone": "🏛️"
        },
        {
            "nome": "BNDigital - Biblioteca Nacional",
            "descricao": "Acervo digital da Fundação Biblioteca Nacional com documentos raros",
            "url": "https://bndigital.bn.gov.br/",
            "destaque": "Obras raras, manuscritos e mapas históricos",
            "categoria": "Governamental",
            "icone": "📜"
        },
        {
            "nome": "BibliON - SP",
            "descricao": "Biblioteca digital do estado de São Paulo com e-books e audiolivros",
            "url": "https://www.biblion.org.br/",
            "destaque": "Empréstimo de best-sellers e lançamentos",
            "categoria": "Governamental",
            "icone": "🏢"
        }
    ],
    "Projetos Internacionais": [
        {
            "nome": "Project Gutenberg",
            "descricao": "A mais antiga biblioteca digital do mundo com livros em domínio público",
            "url": "https://www.gutenberg.org/",
            "destaque": "Literatura mundial clássica em múltiplos formatos",
            "categoria": "Internacional",
            "icone": "🌍"
        },
        {
            "nome": "Open Library",
            "descricao": "Projeto que cria uma página web para cada livro já publicado",
            "url": "https://openlibrary.org/",
            "destaque": "Sistema de empréstimo digital e domínio público",
            "categoria": "Internacional",
            "icone": "📖"
        },
        {
            "nome": "Biblioteca Digital Mundial",
            "descricao": "Projeto da UNESCO com materiais culturais de todo o mundo",
            "url": "https://www.wdl.org/pt/",
            "destaque": "Documentos históricos e culturais multilíngues",
            "categoria": "Internacional",
            "icone": "🎓"
        }
    ],
    "Universidades e Acervos": [
        {
            "nome": "Biblioteca Brasiliana USP",
            "descricao": "Acervo digital da famosa biblioteca Brasiliana Guita e José Mindlin",
            "url": "https://www.bbm.usp.br/",
            "destaque": "Obras raras sobre história do Brasil",
            "categoria": "Acadêmico",
            "icone": "🎓"
        },
        {
            "nome": "SciELO Livros",
            "descricao": "Coleção de livros acadêmicos e científicos em acesso aberto",
            "url": "https://livros.scielo.org/",
            "destaque": "Livros científicos e acadêmicos gratuitos",
            "categoria": "Acadêmico",
            "icone": "🔬"
        }
    ]
}

# Estilos CSS personalizados
def carregar_estilos():
    st.markdown("""
    <style>
    /* Estilos gerais */
    .main-header {
        font-size: 2.5rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    
    .sub-header {
        font-size: 1.8rem;
        color: #264653;
        margin: 1.5rem 0 1rem 0;
        border-bottom: 2px solid #2A9D8F;
        padding-bottom: 0.5rem;
    }
    
    /* Cards */
    .card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 15px;
        padding: 25px;
        margin: 15px 0;
        border-left: 5px solid #2E86AB;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .library-card {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        border-left: 5px solid #2A9D8F;
    }
    
    /* Botões */
    .stButton>button {
        background: linear-gradient(135deg, #2E86AB 0%, #1a5f7a 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #1a5f7a 0%, #2E86AB 100%);
        transform: scale(1.05);
    }
    
    .download-btn {
        background: linear-gradient(135deg, #2A9D8F 0%, #21867a 100%) !important;
    }
    
    /* Mensagens */
    .success-msg {
        background-color: #d4edda;
        color: #155724;
        padding: 12px;
        border-radius: 8px;
        border-left: 5px solid #28a745;
    }
    
    .info-msg {
        background-color: #d1ecf1;
        color: #0c5460;
        padding: 12px;
        border-radius: 8px;
        border-left: 5px solid #17a2b8;
    }
    </style>
    """, unsafe_allow_html=True)

# Funções de banco de dados
def init_db():
    """Inicializa o banco de dados SQLite com todas as tabelas necessárias"""
    conn = sqlite3.connect('livrosolidario.db')
    c = conn.cursor()
    
    # Tabela de usuários
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            localizacao TEXT,
            telefone TEXT,
            reputacao REAL DEFAULT 5.0,
            total_avaliacoes INTEGER DEFAULT 0
        )
    ''')
    
    # Tabela de livros (ATUALIZADA: adicionado tipo e url_download)
    c.execute('''
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            genero TEXT NOT NULL,
            condicao TEXT NOT NULL,
            descricao TEXT,
            id_doador INTEGER NOT NULL,
            id_receptor INTEGER,
            data_doacao TIMESTAMP,
            disponivel BOOLEAN DEFAULT TRUE,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            tipo TEXT DEFAULT 'fisico',  -- 'fisico' ou 'digital'
            url_download TEXT,           -- URL para livros digitais
            FOREIGN KEY (id_doador) REFERENCES usuarios (id),
            FOREIGN KEY (id_receptor) REFERENCES usuarios (id)
        )
    ''')
    
    # Tabela de matches/solicitações
    c.execute('''
        CREATE TABLE IF NOT EXISTS solicitacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_livro INTEGER NOT NULL,
            id_doador INTEGER NOT NULL,
            id_receptor INTEGER NOT NULL,
            status TEXT DEFAULT 'pendente',
            data_solicitacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_resposta TIMESTAMP,
            FOREIGN KEY (id_livro) REFERENCES livros (id),
            FOREIGN KEY (id_doador) REFERENCES usuarios (id),
            FOREIGN KEY (id_receptor) REFERENCES usuarios (id)
        )
    ''')
    
    # Tabela de mensagens
    c.execute('''
        CREATE TABLE IF NOT EXISTS mensagens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_remetente INTEGER NOT NULL,
            id_destinatario INTEGER NOT NULL,
            id_livro INTEGER,
            assunto TEXT NOT NULL,
            mensagem TEXT NOT NULL,
            data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            lida BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (id_remetente) REFERENCES usuarios (id),
            FOREIGN KEY (id_destinatario) REFERENCES usuarios (id),
            FOREIGN KEY (id_livro) REFERENCES livros (id)
        )
    ''')
    
    # Tabela de avaliações
    c.execute('''
        CREATE TABLE IF NOT EXISTS avaliacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_avaliador INTEGER NOT NULL,
            id_avaliado INTEGER NOT NULL,
            id_transacao INTEGER NOT NULL,
            pontuacao INTEGER NOT NULL CHECK (pontuacao >= 1 AND pontuacao <= 5),
            comentario TEXT,
            data_avaliacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (id_avaliador) REFERENCES usuarios (id),
            FOREIGN KEY (id_avaliado) REFERENCES usuarios (id),
            FOREIGN KEY (id_transacao) REFERENCES solicitacoes (id)
        )
    ''')
    
    # Tabela de preferências de usuários
    c.execute('''
        CREATE TABLE IF NOT EXISTS preferencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_usuario INTEGER NOT NULL,
            genero TEXT NOT NULL,
            peso INTEGER DEFAULT 1,
            FOREIGN KEY (id_usuario) REFERENCES usuarios (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(senha):
    """Gera hash da senha usando SHA-256"""
    return hashlib.sha256(senha.encode()).hexdigest()

def verify_password(senha, senha_hash):
    """Verifica se a senha corresponde ao hash"""
    return hash_password(senha) == senha_hash

def get_db_connection():
    """Cria e retorna uma conexão com o banco de dados"""
    return sqlite3.connect('livrosolidario.db')

# Inicializar o banco de dados
init_db()

# Funções de autenticação e gerenciamento de sessão
def check_authentication():
    """Verifica se o usuário está autenticado"""
    if 'autenticado' not in st.session_state:
        st.session_state.autenticado = False
        st.session_state.usuario_atual = None
        st.session_state.email_usuario = None
        st.session_state.id_usuario = None
    
    return st.session_state.autenticado

def login_user(email, senha):
    """Autentica um usuário"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('SELECT id, nome, email, senha_hash FROM usuarios WHERE email = ?', (email,))
    usuario = c.fetchone()
    conn.close()
    
    if usuario and verify_password(senha, usuario[3]):
        st.session_state.autenticado = True
        st.session_state.usuario_atual = usuario[1]  # nome
        st.session_state.email_usuario = usuario[2]  # email
        st.session_state.id_usuario = usuario[0]     # id
        return True
    return False

def register_user(nome, email, senha, localizacao, telefone):
    """Registra um novo usuário"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Verifica se o email já existe
    c.execute('SELECT id FROM usuarios WHERE email = ?', (email,))
    if c.fetchone():
        conn.close()
        return False, "Email já cadastrado"
    
    # Insere o novo usuário
    senha_hash = hash_password(senha)
    c.execute('''
        INSERT INTO usuarios (nome, email, senha_hash, localizacao, telefone)
        VALUES (?, ?, ?, ?, ?)
    ''', (nome, email, senha_hash, localizacao, telefone))
    
    # Adiciona preferências padrão
    usuario_id = c.lastrowid
    generos_preferidos = ["Romance", "Ficção", "Não-Ficção", "Didático", "Infantil"]
    for genero in generos_preferidos:
        c.execute('INSERT INTO preferencias (id_usuario, genero) VALUES (?, ?)', (usuario_id, genero))
    
    conn.commit()
    conn.close()
    return True, "Usuário cadastrado com sucesso"

def logout_user():
    """Desconecta o usuário atual"""
    st.session_state.autenticado = False
    st.session_state.usuario_atual = None
    st.session_state.email_usuario = None
    st.session_state.id_usuario = None

# Funções para gerenciamento de livros
def add_livro(titulo, autor, genero, condicao, descricao, id_doador, tipo='fisico', url_download=None):
    """Adiciona um novo livro ao banco de dados"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO livros (titulo, autor, genero, condicao, descricao, id_doador, tipo, url_download)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (titulo, autor, genero, condicao, descricao, id_doador, tipo, url_download))
    
    conn.commit()
    conn.close()
    return True

def get_livros_disponiveis(filtro_genero=None, filtro_titulo=None, filtro_localizacao=None, filtro_tipo=None):
    """Retorna livros disponíveis com opções de filtro"""
    conn = get_db_connection()
    
    query = '''
        SELECT l.*, u.nome as nome_doador, u.localizacao, u.reputacao
        FROM livros l 
        LEFT JOIN usuarios u ON l.id_doador = u.id 
        WHERE l.disponivel = TRUE
    '''
    params = []
    
    if filtro_genero and filtro_genero != "Todos":
        query += " AND l.genero = ?"
        params.append(filtro_genero)
    
    if filtro_titulo:
        query += " AND l.titulo LIKE ?"
        params.append(f'%{filtro_titulo}%')
        
    if filtro_localizacao:
        query += " AND u.localizacao LIKE ?"
        params.append(f'%{filtro_localizacao}%')
    
    if filtro_tipo and filtro_tipo != "Todos":
        query += " AND l.tipo = ?"
        params.append(filtro_tipo)
    
    query += " ORDER BY l.tipo, l.data_cadastro DESC"
    
    livros_df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return livros_df

def solicitar_livro(id_livro, id_doador, id_receptor):
    """Cria uma solicitação para um livro"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Verifica o tipo do livro
    c.execute('SELECT tipo, url_download, titulo FROM livros WHERE id = ?', (id_livro,))
    livro_info = c.fetchone()
    
    if not livro_info:
        conn.close()
        return False, "Livro não encontrado"
    
    tipo_livro, url_download, titulo_livro = livro_info
    
    # Para livros digitais, aprovação é automática
    if tipo_livro == 'digital':
        # Cria solicitação já aceita
        c.execute('''
            INSERT INTO solicitacoes (id_livro, id_doador, id_receptor, status, data_resposta)
            VALUES (?, ?, ?, 'aceita', CURRENT_TIMESTAMP)
        ''', (id_livro, id_doador, id_receptor))
        
        # Obtém informações do receptor para enviar o link
        c.execute('SELECT email, nome FROM usuarios WHERE id = ?', (id_receptor,))
        receptor_info = c.fetchone()
        
        conn.commit()
        conn.close()
        
        # Envia email com link de download
        if receptor_info:
            assunto = f"📖 Download disponível: {titulo_livro}"
            mensagem = f"""
            Olá {receptor_info[1]}!
            
            Parabéns! Seu download do livro "{titulo_livro}" está disponível.
            
            📎 **Link para download:** {url_download}
            
            Aproveite a leitura!
            
            Atenciosamente,
            Equipe LivroSolidário
            """
            enviar_email(receptor_info[0], assunto, mensagem)
        
        return True, "Download disponível! Verifique seu email para o link."
    
    else:
        # Código original para livros físicos...
        c.execute('''
            SELECT id FROM solicitacoes 
            WHERE id_livro = ? AND id_receptor = ? AND status = 'pendente'
        ''', (id_livro, id_receptor))
        
        if c.fetchone():
            conn.close()
            return False, "Você já tem uma solicitação pendente para este livro"
        
        c.execute('''
            INSERT INTO solicitacoes (id_livro, id_doador, id_receptor)
            VALUES (?, ?, ?)
        ''', (id_livro, id_doador, id_receptor))
        
        # Obtém informações para o email (código original)
        c.execute('SELECT email, nome FROM usuarios WHERE id = ?', (id_doador,))
        doador_info = c.fetchone()
        
        c.execute('SELECT email, nome FROM usuarios WHERE id = ?', (id_receptor,))
        receptor_info = c.fetchone()
        
        conn.commit()
        conn.close()
        
        if doador_info and receptor_info:
            assunto = f"📚 Nova solicitação para seu livro: {titulo_livro}"
            mensagem = f"""
            Olá {doador_info[1]}!
            
            Você recebeu uma nova solicitação para o livro "{titulo_livro}" de {receptor_info[1]}.
            
            Acesse a plataforma LivroSolidário para visualizar e responder à solicitação.
            
            Atenciosamente,
            Equipe LivroSolidário
            """
            enviar_email(doador_info[0], assunto, mensagem)
        
        return True, "Solicitação enviada com sucesso!"

def get_minhas_solicitacoes(id_usuario):
    """Retorna as solicitações do usuário atual"""
    conn = get_db_connection()
    
    query = '''
        SELECT s.*, l.titulo, l.autor, u.nome as nome_doador, u.reputacao
        FROM solicitacoes s
        JOIN livros l ON s.id_livro = l.id
        JOIN usuarios u ON s.id_doador = u.id
        WHERE s.id_receptor = ?
        ORDER BY s.data_solicitacao DESC
    '''
    
    solicitacoes_df = pd.read_sql_query(query, conn, params=(id_usuario,))
    conn.close()
    return solicitacoes_df

def get_solicitacoes_recebidas(id_doador):
    """Retorna as solicitações recebidas por um doador"""
    conn = get_db_connection()
    
    query = '''
        SELECT s.*, l.titulo, l.autor, u.nome as nome_receptor, u.localizacao, u.reputacao
        FROM solicitacoes s
        JOIN livros l ON s.id_livro = l.id
        JOIN usuarios u ON s.id_receptor = u.id
        WHERE s.id_doador = ? AND s.status = 'pendente'
        ORDER BY s.data_solicitacao DESC
    '''
    
    solicitacoes_df = pd.read_sql_query(query, conn, params=(id_doador,))
    conn.close()
    return solicitacoes_df

def responder_solicitacao(id_solicitacao, aceitar):
    """Responde a uma solicitação (aceitar ou recusar)"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Obtém informações da solicitação para notificação
    c.execute('''
        SELECT s.id_receptor, s.id_livro, u.email, u.nome, l.titulo 
        FROM solicitacoes s
        JOIN usuarios u ON s.id_receptor = u.id
        JOIN livros l ON s.id_livro = l.id
        WHERE s.id = ?
    ''', (id_solicitacao,))
    
    solicitacao_info = c.fetchone()
    
    # Atualiza o status da solicitação
    novo_status = "aceita" if aceitar else "recusada"
    c.execute('''
        UPDATE solicitacoes 
        SET status = ?, data_resposta = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (novo_status, id_solicitacao))
    
    # Se aceita, marca o livro como indisponível
    if aceitar:
        c.execute('''
            UPDATE livros 
            SET disponivel = FALSE, id_receptor = (
                SELECT id_receptor FROM solicitacoes WHERE id = ?
            ), data_doacao = CURRENT_TIMESTAMP
            WHERE id = (SELECT id_livro FROM solicitacoes WHERE id = ?)
        ''', (id_solicitacao, id_solicitacao))
    
    conn.commit()
    conn.close()
    
    # Envia email de notificação
    if solicitacao_info:
        if aceitar:
            assunto = f"✅ Sua solicitação foi aceita: {solicitacao_info[4]}"
            mensagem = f"""
            Olá {solicitacao_info[3]}!
            
            Sua solicitação para o livro "{solicitacao_info[4]}" foi aceita!
            
            Entre em contato com o doador para combinar os detalhes da entrega.
            
            Atenciosamente,
            Equipe LivroSolidário
            """
        else:
            assunto = f"❌ Sua solicitação foi recusada: {solicitacao_info[4]}"
            mensagem = f"""
            Olá {solicitacao_info[3]}!
            
            Infelizmente, sua solicitação para o livro "{solicitacao_info[4]}" foi recusada.
            
            Não desanime! Explore outros livros disponíveis em nossa plataforma.
            
            Atenciosamente,
            Equipe LivroSolidário
            """
        
        enviar_email(solicitacao_info[2], assunto, mensagem)
    
    return True

# Sistema de mensagens
def enviar_mensagem(id_remetente, id_destinatario, assunto, mensagem, id_livro=None):
    """Envia uma mensagem entre usuários"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO mensagens (id_remetente, id_destinatario, id_livro, assunto, mensagem)
        VALUES (?, ?, ?, ?, ?)
    ''', (id_remetente, id_destinatario, id_livro, assunto, mensagem))
    
    # Obtém informações para notificação por email
    c.execute('SELECT email, nome FROM usuarios WHERE id = ?', (id_destinatario,))
    destinatario_info = c.fetchone()
    
    c.execute('SELECT email, nome FROM usuarios WHERE id = ?', (id_remetente,))
    remetente_info = c.fetchone()
    
    conn.commit()
    conn.close()
    
    # Envia email de notificação
    if destinatario_info and remetente_info:
        assunto_email = f"✉️ Nova mensagem de {remetente_info[1]} no LivroSolidário"
        mensagem_email = f"""
        Olá {destinatario_info[1]}!
        
        Você recebeu uma nova mensagem de {remetente_info[1]} na plataforma LivroSolidário.
        
        Assunto: {assunto}
        
        Mensagem:
        {mensagem}
        
        Acesse a plataforma para responder.
        
        Atenciosamente,
        Equipe LivroSolidário
        """
        
        enviar_email(destinatario_info[0], assunto_email, mensagem_email)
    
    return True

def get_mensagens_usuario(id_usuario):
    """Retorna todas as mensagens de um usuário"""
    conn = get_db_connection()
    
    query = '''
        SELECT m.*, 
               u_remetente.nome as nome_remetente,
               u_destinatario.nome as nome_destinatario,
               l.titulo as titulo_livro
        FROM mensagens m
        JOIN usuarios u_remetente ON m.id_remetente = u_remetente.id
        JOIN usuarios u_destinatario ON m.id_destinatario = u_destinatario.id
        LEFT JOIN livros l ON m.id_livro = l.id
        WHERE m.id_remetente = ? OR m.id_destinatario = ?
        ORDER BY m.data_envio DESC
    '''
    
    mensagens_df = pd.read_sql_query(query, conn, params=(id_usuario, id_usuario))
    conn.close()
    return mensagens_df

def marcar_mensagem_como_lida(id_mensagem):
    """Marca uma mensagem como lida"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('UPDATE mensagens SET lida = TRUE WHERE id = ?', (id_mensagem,))
    
    conn.commit()
    conn.close()
    return True

# Sistema de avaliações
def adicionar_avaliacao(id_avaliador, id_avaliado, id_transacao, pontuacao, comentario):
    """Adiciona uma avaliação para um usuário"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Verifica se já existe uma avaliação para esta transação
    c.execute('''
        SELECT id FROM avaliacoes 
        WHERE id_avaliador = ? AND id_transacao = ?
    ''', (id_avaliador, id_transacao))
    
    if c.fetchone():
        conn.close()
        return False, "Você já avaliou esta transação"
    
    # Adiciona a avaliação
    c.execute('''
        INSERT INTO avaliacoes (id_avaliador, id_avaliado, id_transacao, pontuacao, comentario)
        VALUES (?, ?, ?, ?, ?)
    ''', (id_avaliador, id_avaliado, id_transacao, pontuacao, comentario))
    
    # Atualiza a reputação do usuário avaliado
    c.execute('SELECT reputacao, total_avaliacoes FROM usuarios WHERE id = ?', (id_avaliado,))
    usuario_info = c.fetchone()
    
    if usuario_info:
        nova_reputacao = ((usuario_info[0] * usuario_info[1]) + pontuacao) / (usuario_info[1] + 1)
        c.execute('''
            UPDATE usuarios 
            SET reputacao = ?, total_avaliacoes = total_avaliacoes + 1 
            WHERE id = ?
        ''', (nova_reputacao, id_avaliado))
    
    conn.commit()
    conn.close()
    return True, "Avaliação registrada com sucesso!"

def get_avaliacoes_usuario(id_usuario):
    """Retorna todas as avaliações de um usuário"""
    conn = get_db_connection()
    
    query = '''
        SELECT a.*, u.nome as nome_avaliador, l.titulo as titulo_livro
        FROM avaliacoes a
        JOIN usuarios u ON a.id_avaliador = u.id
        JOIN solicitacoes s ON a.id_transacao = s.id
        JOIN livros l ON s.id_livro = l.id
        WHERE a.id_avaliado = ?
        ORDER BY a.data_avaliacao DESC
    '''
    
    avaliacoes_df = pd.read_sql_query(query, conn, params=(id_usuario,))
    conn.close()
    return avaliacoes_df

# Sistema de recomendações
def get_recomendacoes_livros(id_usuario, limite=5):
    """Gera recomendações de livros para um usuário baseado em suas preferências"""
    conn = get_db_connection()
    
    # Obtém preferências do usuário
    preferencias_df = pd.read_sql_query(
        'SELECT genero, peso FROM preferencias WHERE id_usuario = ? ORDER BY peso DESC', 
        conn, params=(id_usuario,)
    )
    
    if preferencias_df.empty:
        # Se não há preferências, retorna livros mais recentes
        query = '''
            SELECT l.*, u.nome as nome_doador, u.localizacao, u.reputacao
            FROM livros l 
            JOIN usuarios u ON l.id_doador = u.id 
            WHERE l.disponivel = TRUE
            ORDER BY l.data_cadastro DESC
            LIMIT ?
        '''
        recomendacoes_df = pd.read_sql_query(query, conn, params=(limite,))
    else:
        # Gera recomendações baseadas nas preferências
        generos_preferidos = preferencias_df['genero'].tolist()
        placeholders = ','.join(['?'] * len(generos_preferidos))
        
        query = f'''
            SELECT l.*, u.nome as nome_doador, u.localizacao, u.reputacao,
                   CASE 
                     WHEN l.genero IN ({placeholders}) THEN 1 
                     ELSE 0 
                   END as preferido
            FROM livros l 
            JOIN usuarios u ON l.id_doador = u.id 
            WHERE l.disponivel = TRUE
            ORDER BY preferido DESC, u.reputacao DESC, l.data_cadastro DESC
            LIMIT ?
        '''
        
        recomendacoes_df = pd.read_sql_query(
            query, conn, params=(*generos_preferidos, limite)
        )
    
    conn.close()
    return recomendacoes_df

def atualizar_preferencias(id_usuario, generos_preferidos):
    """Atualiza as preferências de gênero de um usuário"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Remove preferências existentes
    c.execute('DELETE FROM preferencias WHERE id_usuario = ?', (id_usuario,))
    
    # Adiciona novas preferências
    for genero in generos_preferidos:
        c.execute('INSERT INTO preferencias (id_usuario, genero) VALUES (?, ?)', (id_usuario, genero))
    
    conn.commit()
    conn.close()
    return True

# Sistema de notificações por email
def enviar_email(destinatario, assunto, mensagem):
    """Envia um email para o destinatário"""
    try:
        # Configuração do servidor SMTP
        server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
        server.starttls()
        server.login(EMAIL_CONFIG['sender'], EMAIL_CONFIG['password'])
        
        # Criando a mensagem
        msg = MIMEMultipart()
        msg['From'] = EMAIL_CONFIG['sender']
        msg['To'] = destinatario
        msg['Subject'] = assunto
        
        msg.attach(MIMEText(mensagem, 'plain'))
        
        # Enviando o email
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Erro ao enviar email: {e}")
        return False

# Geração de relatórios PDF
def gerar_relatorio_usuario(id_usuario):
    """Gera um relatório PDF com as atividades do usuário"""
    conn = get_db_connection()
    
    # Obtém informações do usuário
    usuario_df = pd.read_sql_query(
        'SELECT nome, email, localizacao, reputacao, total_avaliacoes FROM usuarios WHERE id = ?', 
        conn, params=(id_usuario,)
    )
    
    # Obtém livros doados
    livros_doados_df = pd.read_sql_query(
        'SELECT titulo, autor, genero, condicao, data_cadastro, disponivel FROM livros WHERE id_doador = ?', 
        conn, params=(id_usuario,)
    )
    
    # Obtém livros recebidos
    livros_recebidos_df = pd.read_sql_query(
        'SELECT titulo, autor, genero, condicao, data_doacao FROM livros WHERE id_receptor = ?', 
        conn, params=(id_usuario,)
    )
    
    # Obtém avaliações
    avaliacoes_df = pd.read_sql_query(
        '''SELECT a.pontuacao, a.comentario, a.data_avaliacao, u.nome as avaliador 
           FROM avaliacoes a 
           JOIN usuarios u ON a.id_avaliador = u.id 
           WHERE a.id_avaliado = ?''', 
        conn, params=(id_usuario,)
    )
    
    conn.close()
    
    # Cria o PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Adiciona título
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Relatório do Usuário - LivroSolidário", 0, 1, 'C')
    pdf.ln(10)
    
    # Informações do usuário
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Informações Pessoais", 0, 1)
    pdf.set_font("Arial", '', 12)
    
    usuario_info = usuario_df.iloc[0]
    pdf.cell(0, 10, f"Nome: {usuario_info['nome']}", 0, 1)
    pdf.cell(0, 10, f"Email: {usuario_info['email']}", 0, 1)
    pdf.cell(0, 10, f"Localização: {usuario_info['localizacao']}", 0, 1)
    pdf.cell(0, 10, f"Reputação: {usuario_info['reputacao']:.1f}/5.0 ({usuario_info['total_avaliacoes']} avaliações)", 0, 1)
    pdf.ln(10)
    
    # Livros doados
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, f"Livros Doados ({len(livros_doados_df)})", 0, 1)
    
    if not livros_doados_df.empty:
        pdf.set_font("Arial", '', 12)
        for _, livro in livros_doados_df.iterrows():
            status = "Disponível" if livro['disponivel'] else "Doado"
            pdf.cell(0, 10, f"- {livro['titulo']} por {livro['autor']} ({status})", 0, 1)
    else:
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, "Nenhum livro doado ainda.", 0, 1)
    pdf.ln(10)
    
    # Livros recebidos
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, f"Livros Recebidos ({len(livros_recebidos_df)})", 0, 1)
    
    if not livros_recebidos_df.empty:
        pdf.set_font("Arial", '', 12)
        for _, livro in livros_recebidos_df.iterrows():
            pdf.cell(0, 10, f"- {livro['titulo']} por {livro['autor']}", 0, 1)
    else:
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, "Nenhum livro recebido ainda.", 0, 1)
    pdf.ln(10)
    
    # Avaliações
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, f"Avaliações Recebidas ({len(avaliacoes_df)})", 0, 1)
    
    if not avaliacoes_df.empty:
        pdf.set_font("Arial", '', 12)
        for _, avaliacao in avaliacoes_df.iterrows():
            pdf.cell(0, 10, f"- {avaliacao['avaliador']}: {avaliacao['pontuacao']}/5", 0, 1)
            if avaliacao['comentario']:
                pdf.multi_cell(0, 10, f"  Comentário: {avaliacao['comentario']}")
            pdf.cell(0, 10, f"  Data: {avaliacao['data_avaliacao']}", 0, 1)
            pdf.ln(5)
    else:
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, "Nenhuma avaliação recebida ainda.", 0, 1)
    
    # Salva o PDF em um arquivo temporário
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
    pdf.output(temp_file.name)
    
    return temp_file.name

# Funções de página
def mostrar_pagina_inicio():
    st.markdown('<div class="main-header">📚 Bem-vindo ao LivroSolidário!</div>', unsafe_allow_html=True)
    
    # Hero Section
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("""
        <div class="card">
        <h3>🌍 Conectando Leitores, Transformando Vidas</h3>
        <p>Esta plataforma conecta pessoas que desejam doar livros com aquelas que precisam deles, 
        além de oferecer acesso a milhares de livros digitais gratuitos em domínio público.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-card">
        <h3>🚀 Novidade!</h3>
        <p>Agora com <strong>Biblioteca Digital</strong> integrada!</p>
        <p>📚 +8 fontes confiáveis</p>
        <p>💾 Download gratuito</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Como funciona
    st.markdown('<div class="sub-header">🎯 Como Funciona</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
            <div style="font-size: 2rem;">👤</div>
            <h4>1. Cadastre-se</h4>
            <p>Crie sua conta na plataforma</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
            <div style="font-size: 2rem;">📚</div>
            <h4>2. Doe ou Busque</h4>
            <p>Cadastre livros ou encontre obras</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
            <div style="font-size: 2rem;">💾</div>
            <h4>3. Biblioteca Digital</h4>
            <p>Acesse livros gratuitos</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
            <div style="font-size: 2rem;">🤝</div>
            <h4>4. Compartilhe</h4>
            <p>Espalhe o amor pela leitura!</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Estatísticas
    conn = get_db_connection()
    total_livros = pd.read_sql_query('SELECT COUNT(*) as total FROM livros', conn).iloc[0]['total']
    livros_disponiveis = pd.read_sql_query('SELECT COUNT(*) as total FROM livros WHERE disponivel = TRUE', conn).iloc[0]['total']
    livros_digitais = pd.read_sql_query("SELECT COUNT(*) as total FROM livros WHERE tipo = 'digital'", conn).iloc[0]['total']
    doacoes_realizadas = total_livros - livros_disponiveis
    total_usuarios = pd.read_sql_query('SELECT COUNT(*) as total FROM usuarios', conn).iloc[0]['total']
    conn.close()
    
    st.markdown('<div class="sub-header">📊 Estatísticas da Plataforma</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("📚 Total de Livros", total_livros)
    col2.metric("📖 Livros Disponíveis", livros_disponiveis)
    col3.metric("💾 Livros Digitais", livros_digitais)
    col4.metric("🔄 Doações Realizadas", doacoes_realizadas)
    col5.metric("👥 Usuários Cadastrados", total_usuarios)
    
    if not check_authentication():
        st.markdown("""
        <div class="info-msg">
        <h4>💡 Comece Agora!</h4>
        <p>Faça login ou registre-se para acessar todas as funcionalidades da plataforma!</p>
        </div>
        """, unsafe_allow_html=True)

def mostrar_pagina_login():
    st.markdown('<div class="main-header">🔐 Login</div>', unsafe_allow_html=True)
    
    with st.form("login_form"):
        email = st.text_input("📧 Email")
        senha = st.text_input("🔒 Senha", type="password")
        
        submitted = st.form_submit_button("🚀 Entrar", use_container_width=True)
        
        if submitted:
            if email and senha:
                if login_user(email, senha):
                    st.success(f"🎉 Bem-vindo(a) de volta, {st.session_state.usuario_atual}!")
                    st.experimental_rerun()
                else:
                    st.error("❌ Email ou senha incorretos")
            else:
                st.error("⚠️ Por favor, preencha todos os campos")

def mostrar_pagina_registro():
    st.markdown('<div class="main-header">📝 Registrar Nova Conta</div>', unsafe_allow_html=True)
    
    with st.form("registro_form"):
        nome = st.text_input("👤 Nome Completo*")
        email = st.text_input("📧 Email*")
        senha = st.text_input("🔒 Senha*", type="password")
        confirmar_senha = st.text_input("🔁 Confirmar Senha*", type="password")
        localizacao = st.text_input("📍 Cidade/Estado")
        telefone = st.text_input("📞 Telefone (opcional)")
        
        submitted = st.form_submit_button("✨ Criar Conta", use_container_width=True)
        
        if submitted:
            if not all([nome, email, senha, confirmar_senha]):
                st.error("⚠️ Por favor, preencha todos os campos obrigatórios (*)")
            elif senha != confirmar_senha:
                st.error("🔁 As senhas não coincidem")
            elif len(senha) < 6:
                st.error("📏 A senha deve ter pelo menos 6 caracteres")
            else:
                sucesso, mensagem = register_user(nome, email, senha, localizacao, telefone)
                if sucesso:
                    st.success(f"✅ {mensagem}")
                    st.info("💡 Agora você pode fazer login na plataforma")
                else:
                    st.error(f"❌ {mensagem}")

def mostrar_pagina_doar_livro():
    st.markdown('<div class="main-header">📦 Doe um Livro</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📚 Livro Físico", "💾 Livro Digital"])
    
    with tab1:
        st.markdown("### 📖 Cadastrar Livro Físico para Doação")
        with st.form("doar_livro_fisico_form"):
            titulo = st.text_input("Título do Livro*")
            autor = st.text_input("Autor*")
            genero = st.selectbox("Gênero*", ["Selecione", "Romance", "Ficção", "Não-Ficção", "Didático", "Infantil", "Outro"])
            condicao = st.selectbox("Condição do Livro*", ["Selecione", "Nova", "Pouco Usada", "Boa", "Usada"])
            descricao = st.text_area("Descrição (opcional)", help="Informações adicionais sobre o livro")
            
            submitted = st.form_submit_button("📦 Cadastrar Livro para Doação")
            
            if submitted:
                if not all([titulo, autor, genero != "Selecione", condicao != "Selecione"]):
                    st.error("Por favor, preencha todos os campos obrigatórios (*)")
                else:
                    if add_livro(titulo, autor, genero, condicao, descricao, st.session_state.id_usuario, 'fisico'):
                        st.success("📚 Livro físico cadastrado com sucesso! Obrigado pela doação.")
                    else:
                        st.error("Erro ao cadastrar livro. Tente novamente.")
    
    with tab2:
        st.markdown("### 💾 Compartilhar Livro Digital")
        st.info("""
        **Compartilhe links para livros de domínio público ou gratuitos!**
        - Livros devem ser legalmente distribuíveis
        - Preferência por sites oficiais e confiáveis
        - Respeite os direitos autorais
        """)
        
        with st.form("doar_livro_digital_form"):
            titulo = st.text_input("Título do Livro*")
            autor = st.text_input("Autor*")
            genero = st.selectbox("Gênero*", ["Selecione", "Romance", "Ficção", "Não-Ficção", "Didático", "Infantil", "Outro"])
            url_download = st.text_input("URL para Download*", help="Link direto para o livro")
            descricao = st.text_area("Descrição (opcional)")
            
            submitted = st.form_submit_button("💾 Compartilhar Livro Digital")
            
            if submitted:
                if not all([titulo, autor, genero != "Selecione", url_download]):
                    st.error("Por favor, preencha todos os campos obrigatórios (*)")
                else:
                    if add_livro(titulo, autor, genero, "Digital", descricao, st.session_state.id_usuario, 'digital', url_download):
                        st.success("💾 Livro digital compartilhado com sucesso!")
                    else:
                        st.error("Erro ao compartilhar livro. Tente novamente.")

def mostrar_pagina_buscar_livros(autenticado):
    st.markdown('<div class="main-header">🔍 Buscar Livros Disponíveis</div>', unsafe_allow_html=True)
    
    # Filtros expandidos
    with st.expander("🎯 Filtros de Busca", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            filtro_titulo = st.text_input("📖 Filtrar por título")
        with col2:
            generos = ["Todos"] + get_generos_disponiveis()
            filtro_genero = st.selectbox("📚 Filtrar por gênero", generos)
        with col3:
            filtro_localizacao = st.text_input("📍 Filtrar por localização")
        with col4:
            filtro_tipo = st.selectbox("📱 Tipo de Livro", ["Todos", "fisico", "digital"])
    
    # Buscar livros
    livros_df = get_livros_disponiveis(
        filtro_genero if filtro_genero != "Todos" else None,
        filtro_titulo if filtro_titulo else None,
        filtro_localizacao if filtro_localizacao else None,
        filtro_tipo if filtro_tipo != "Todos" else None
    )
    
    # Exibir resultados
    if len(livros_df) > 0:
        st.markdown(f'<div class="success-msg">🎉 Encontramos <strong>{len(livros_df)}</strong> livro(s) com seus filtros!</div>', unsafe_allow_html=True)
        
        for _, livro in livros_df.iterrows():
            # Definir cor e ícone baseado no tipo
            if livro['tipo'] == 'digital':
                cor_borda = "5px solid #2A9D8F"
                icone = "💾"
                badge = "📱 DIGITAL"
            else:
                cor_borda = "5px solid #2E86AB"
                icone = "📖"
                badge = "📚 FÍSICO"
            
            with st.container():
                st.markdown(f"""
                <div style="border-left: {cor_borda}; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                            padding: 20px; border-radius: 10px; margin: 15px 0; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3>{icone} {livro['titulo']} - {livro['autor']}</h3>
                        <span style="background: {'#2A9D8F' if livro['tipo'] == 'digital' else '#2E86AB'}; 
                                    color: white; padding: 5px 10px; border-radius: 15px; font-size: 0.8em;">
                            {badge}
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Gênero:** {livro['genero']}")
                    st.write(f"**Condição:** {livro['condicao']}")
                    if livro['tipo'] == 'fisico':
                        st.write(f"**Localização:** {livro['localizacao']}")
                        st.write(f"**Reputação do doador:** ⭐ {livro['reputacao']:.1f}/5.0")
                
                with col2:
                    if livro['descricao']:
                        st.write(f"**Descrição:** {livro['descricao']}")
                    if livro['tipo'] == 'fisico':
                        st.write(f"**Doador:** {livro['nome_doador']}")
                    st.write(f"**Disponível desde:** {pd.to_datetime(livro['data_cadastro']).strftime('%d/%m/%Y')}")
                
                # Botões de ação
                col1, col2, col3 = st.columns([2,1,1])
                
                if livro['tipo'] == 'digital' and livro['url_download']:
                    with col1:
                        if st.button("📥 Baixar Agora", key=f"download_{livro['id']}", use_container_width=True):
                            st.markdown(f'[📖 Clique aqui para baixar]({livro["url_download"]})', unsafe_allow_html=True)
                            st.success("Redirecionando para download...")
                else:
                    with col1:
                        if autenticado:
                            if st.button("🎯 Solicitar este livro", key=f"solicitar_{livro['id']}", use_container_width=True):
                                sucesso, mensagem = solicitar_livro(
                                    livro['id'], livro['id_doador'], st.session_state.id_usuario
                                )
                                if sucesso:
                                    st.success(mensagem)
                                else:
                                    st.error(mensagem)
                        else:
                            st.info("🔒 Faça login para solicitar este livro")
                
                with col2:
                    if st.button("💬 Mensagem", key=f"msg_{livro['id']}", use_container_width=True):
                        if autenticado:
                            if livro['tipo'] == 'fisico':
                                st.session_state.responder_mensagem = {
                                    'destinatario': livro['id_doador'],
                                    'nome_destinatario': livro['nome_doador'],
                                    'assunto': f"Interesse no livro: {livro['titulo']}",
                                    'id_livro': livro['id']
                                }
                                st.experimental_rerun()
                        else:
                            st.warning("Faça login para enviar mensagens")
                
                with col3:
                    if st.button("📌 Salvar", key=f"save_{livro['id']}", use_container_width=True):
                        st.info("Funcionalidade em desenvolvimento!")
            
            st.write("---")
    else:
        st.markdown("""
        <div class="info-msg">
        <h4>📭 Nenhum livro encontrado</h4>
        <p>Tente ajustar os filtros de busca ou visite nossa <strong>Biblioteca Digital</strong> para encontrar livros gratuitos!</p>
        </div>
        """, unsafe_allow_html=True)

def mostrar_pagina_biblioteca_digital():
    st.markdown('<div class="main-header">📚 Biblioteca Digital Gratuita</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
    <h3>🌍 Descubra Milhares de Livros Gratuitos</h3>
    <p>Esta seção reúne os melhores sites para baixar livros gratuitos em domínio público. 
    Todos os recursos são legais e confiáveis, oferecendo acesso a obras clássicas, 
    acadêmicas e culturais.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Métricas rápidas
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="metric-card">🏛️<br>Fontes Governamentais<br><h3>3</h3></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card">🌍<br>Projetos Internacionais<br><h3>3</h3></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card">🎓<br>Acervos Acadêmicos<br><h3>2</h3></div>', unsafe_allow_html=True)
    
    # Sites por categoria
    for categoria, sites in BIBLIOTECAS_DIGITAIS.items():
        st.markdown(f'<div class="sub-header">{categoria}</div>', unsafe_allow_html=True)
        
        for site in sites:
            with st.container():
                st.markdown(f"""
                <div class="library-card">
                    <h4>{site['icone']} {site['nome']}</h4>
                    <p><strong>{site['descricao']}</strong></p>
                    <p>🎯 <em>{site['destaque']}</em></p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**🔗 Link:** {site['url']}")
                with col2:
                    if st.button("Acessar Site", key=f"btn_{site['nome']}", use_container_width=True):
                        st.markdown(f'<meta http-equiv="refresh" content="0; url={site["url"]}">', unsafe_allow_html=True)
                        st.success(f"Redirecionando para {site['nome']}...")
            
            st.write("---")
    
    # Seção de dicas
    with st.expander("💡 Dicas para Download Seguro"):
        st.markdown("""
        - **Verifique o formato**: Prefira PDF, EPUB ou MOBI para melhor compatibilidade
        - **Antivirus atualizado**: Sempre tenha um antivírus ativo
        - **Site oficial**: Use apenas os sites recomendados nesta lista
        - **Direitos autorais**: Respeite os direitos autorais das obras
        - **Backup**: Faça backup dos seus livros digitais importantes
        """)

def mostrar_pagina_mensagens():
    st.header("✉️ Mensagens")
    
    tab1, tab2 = st.tabs(["Caixa de Entrada", "Enviar Mensagem"])
    
    with tab1:
        st.subheader("Suas Mensagens")
        mensagens_df = get_mensagens_usuario(st.session_state.id_usuario)
        
        if len(mensagens_df) > 0:
            for _, mensagem in mensagens_df.iterrows():
                # Determina o estilo com base no remetente e se foi lida
                if mensagem['id_remetente'] == st.session_state.id_usuario:
                    estilo = "💬 (Enviada)"
                    cor_borda = "1px solid #e6f3ff"
                else:
                    if mensagem['lida']:
                        estilo = "📨 (Recebida)"
                        cor_borda = "1px solid #f0f0f0"
                    else:
                        estilo = "📨 **NOVA**"
                        cor_borda = "2px solid #007bff"
                
                with st.expander(f"{estilo} {mensagem['assunto']} - {mensagem['nome_remetente']} → {mensagem['nome_destinatario']}"):
                    st.markdown(f"""
                    <div style="border: {cor_borda}; padding: 10px; border-radius: 5px; margin-bottom: 10px;">
                    <p><strong>De:</strong> {mensagem['nome_remetente']}</p>
                    <p><strong>Para:</strong> {mensagem['nome_destinatario']}</p>
                    <p><strong>Data:</strong> {mensagem['data_envio']}</p>
                    {f'<p><strong>Livro:</strong> {mensagem["titulo_livro"]}</p>' if mensagem["titulo_livro"] else ''}
                    <hr>
                    <p>{mensagem['mensagem']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Marcar como lida se for uma mensagem recebida não lida
                    if mensagem['id_destinatario'] == st.session_state.id_usuario and not mensagem['lida']:
                        marcar_mensagem_como_lida(mensagem['id'])
                    
                    # Botão para responder
                    if mensagem['id_remetente'] != st.session_state.id_usuario:
                        if st.button("Responder", key=f"responder_{mensagem['id']}"):
                            st.session_state.responder_mensagem = {
                                'destinatario': mensagem['id_remetente'],
                                'nome_destinatario': mensagem['nome_remetente'],
                                'assunto': f"Re: {mensagem['assunto']}",
                                'id_livro': mensagem['id_livro']
                            }
                            st.experimental_rerun()
        else:
            st.info("Você não tem mensagens.")
    
    with tab2:
        st.subheader("Enviar Nova Mensagem")
        
        # Preencher automaticamente se estiver respondendo uma mensagem
        if 'responder_mensagem' in st.session_state:
            destinatario_default = st.session_state.responder_mensagem['destinatario']
            assunto_default = st.session_state.responder_mensagem['assunto']
            id_livro_default = st.session_state.responder_mensagem['id_livro']
            del st.session_state.responder_mensagem
        else:
            destinatario_default = None
            assunto_default = ""
            id_livro_default = None
        
        # Obter lista de usuários para seleção
        conn = get_db_connection()
        usuarios_df = pd.read_sql_query('SELECT id, nome, email FROM usuarios WHERE id != ?', conn, params=(st.session_state.id_usuario,))
        conn.close()
        
        with st.form("enviar_mensagem_form"):
            # Selecionar destinatário
            options = {f"{row['nome']} ({row['email']})": row['id'] for _, row in usuarios_df.iterrows()}
            destinatario_selecionado = st.selectbox("Destinatário", list(options.keys()), index=0 if not destinatario_default else None)
            id_destinatario = options[destinatario_selecionado]
            
            # Selecionar livro relacionado (opcional)
            conn = get_db_connection()
            livros_df = pd.read_sql_query('SELECT id, titulo FROM livros WHERE disponivel = TRUE', conn)
            conn.close()
            
            options_livros = {"Nenhum": None}
            options_livros.update({f"{row['titulo']}": row['id'] for _, row in livros_df.iterrows()})
            
            livro_selecionado = st.selectbox("Livro relacionado (opcional)", list(options_livros.keys()), index=0)
            id_livro = options_livros[livro_selecionado]
            
            assunto = st.text_input("Assunto", value=assunto_default)
            mensagem = st.text_area("Mensagem", height=150)
            
            submitted = st.form_submit_button("Enviar Mensagem")
            
            if submitted:
                if assunto and mensagem:
                    if enviar_mensagem(st.session_state.id_usuario, id_destinatario, assunto, mensagem, id_livro):
                        st.success("Mensagem enviada com sucesso!")
                    else:
                        st.error("Erro ao enviar mensagem. Tente novamente.")
                else:
                    st.error("Por favor, preencha todos os campos obrigatórios.")

def mostrar_pagina_minhas_solicitacoes():
    st.header("📋 Minhas Solicitações")
    
    tab1, tab2 = st.tabs(["Solicitações Enviadas", "Solicitações Recebidas"])
    
    with tab1:
        st.subheader("Solicitações que você enviou")
        solicitacoes_df = get_minhas_solicitacoes(st.session_state.id_usuario)
        
        if len(solicitacoes_df) > 0:
            for _, solicitacao in solicitacoes_df.iterrows():
                status_color = {
                    'pendente': '🟡',
                    'aceita': '🟢',
                    'recusada': '🔴'
                }
                
                with st.expander(f"{solicitacao['titulo']} - {solicitacao['autor']} {status_color[solicitacao['status']]}"):
                    st.write(f"**Status:** {solicitacao['status'].capitalize()}")
                    st.write(f"**Data da solicitação:** {pd.to_datetime(solicitacao['data_solicitacao']).strftime('%d/%m/%Y %H:%M')}")
                    
                    if solicitacao['data_resposta']:
                        st.write(f"**Data da resposta:** {pd.to_datetime(solicitacao['data_resposta']).strftime('%d/%m/%Y %H:%M')}")
                    
                    st.write(f"**Doador:** {solicitacao['nome_doador']}")
                    st.write(f"**Reputação do doador:** {solicitacao['reputacao']:.1f}/5.0")
                    
                    # Botão para avaliar se a solicitação foi aceita
                    if solicitacao['status'] == 'aceita':
                        if st.button("Avaliar esta transação", key=f"avaliar_{solicitacao['id']}"):
                            with st.form(f"avaliacao_form_{solicitacao['id']}"):
                                pontuacao = st.slider("Pontuação", 1, 5, 5, key=f"pontuacao_{solicitacao['id']}")
                                comentario = st.text_area("Comentário (opcional)", key=f"comentario_{solicitacao['id']}")
                                
                                if st.form_submit_button("Enviar Avaliação"):
                                    sucesso, mensagem = adicionar_avaliacao(
                                        st.session_state.id_usuario, 
                                        solicitacao['id_doador'], 
                                        solicitacao['id'], 
                                        pontuacao, 
                                        comentario
                                    )
                                    if sucesso:
                                        st.success(mensagem)
                                    else:
                                        st.error(mensagem)
        else:
            st.info("Você ainda não enviou nenhuma solicitação.")
    
    with tab2:
        st.subheader("Solicitações recebidas para seus livros")
        solicitacoes_df = get_solicitacoes_recebidas(st.session_state.id_usuario)
        
        if len(solicitacoes_df) > 0:
            for _, solicitacao in solicitacoes_df.iterrows():
                with st.expander(f"{solicitacao['titulo']} - {solicitacao['autor']}"):
                    st.write(f"**Receptor:** {solicitacao['nome_receptor']}")
                    st.write(f"**Localização:** {solicitacao['localizacao']}")
                    st.write(f"**Reputação:** {solicitacao['reputacao']:.1f}/5.0")
                    st.write(f"**Data da solicitação:** {pd.to_datetime(solicitacao['data_solicitacao']).strftime('%d/%m/%Y %H:%M')}")
                    
                    col1, col2 = st.columns(2)
                    if col1.button("Aceitar", key=f"aceitar_{solicitacao['id']}"):
                        responder_solicitacao(solicitacao['id'], True)
                        st.success("Solicitação aceita! O receptor será notificado.")
                        st.experimental_rerun()
                    
                    if col2.button("Recusar", key=f"recusar_{solicitacao['id']}"):
                        responder_solicitacao(solicitacao['id'], False)
                        st.info("Solicitação recusada.")
                        st.experimental_rerun()
        else:
            st.info("Você não tem solicitações pendentes.")

def mostrar_pagina_minha_conta():
    st.header("👤 Minha Conta")
    
    # Obter informações do usuário
    conn = get_db_connection()
    usuario_df = pd.read_sql_query(
        'SELECT nome, email, localizacao, telefone, reputacao, total_avaliacoes FROM usuarios WHERE id = ?', 
        conn, params=(st.session_state.id_usuario,)
    )
    
    preferencias_df = pd.read_sql_query(
        'SELECT genero FROM preferencias WHERE id_usuario = ?', 
        conn, params=(st.session_state.id_usuario,)
    )
    conn.close()
    
    usuario_info = usuario_df.iloc[0]
    generos_preferidos = preferencias_df['genero'].tolist()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Informações Pessoais")
        st.write(f"**Nome:** {usuario_info['nome']}")
        st.write(f"**Email:** {usuario_info['email']}")
        st.write(f"**Localização:** {usuario_info['localizacao']}")
        st.write(f"**Telefone:** {usuario_info['telefone']}")
        st.write(f"**Reputação:** {usuario_info['reputacao']:.1f}/5.0 ({usuario_info['total_avaliacoes']} avaliações)")
        
        # Gerar relatório PDF
        if st.button("📊 Gerar Relatório em PDF"):
            with st.spinner("Gerando relatório..."):
                pdf_path = gerar_relatorio_usuario(st.session_state.id_usuario)
                
                with open(pdf_path, "rb") as pdf_file:
                    pdf_bytes = pdf_file.read()
                
                st.download_button(
                    label="⬇️ Baixar Relatório",
                    data=pdf_bytes,
                    file_name=f"relatorio_livrosolidario_{usuario_info['nome']}.pdf",
                    mime="application/pdf"
                )
                
                # Limpar arquivo temporário
                os.unlink(pdf_path)
    
    with col2:
        st.subheader("Preferências de Leitura")
        st.info("Selecione os gêneros literários que mais te interessam:")
        
        todos_generos = ["Romance", "Ficção", "Não-Ficção", "Didático", "Infantil", "Outro"]
        generos_selecionados = st.multiselect(
            "Gêneros preferidos",
            options=todos_generos,
            default=generos_preferidos
        )
        
        if st.button("Salvar Preferências"):
            if generos_selecionados:
                atualizar_preferencias(st.session_state.id_usuario, generos_selecionados)
                st.success("Preferências salvas com sucesso!")
            else:
                st.error("Selecione pelo menos um gênero preferido.")
    
    # Avaliações recebidas
    st.subheader("📝 Avaliações Recebidas")
    avaliacoes_df = get_avaliacoes_usuario(st.session_state.id_usuario)
    
    if len(avaliacoes_df) > 0:
        for _, avaliacao in avaliacoes_df.iterrows():
            # Exibir estrelas baseadas na pontuação
            estrelas = "⭐" * avaliacao['pontuacao'] + "☆" * (5 - avaliacao['pontuacao'])
            
            with st.expander(f"{estrelas} - {avaliacao['nome_avaliador']} - {avaliacao['titulo_livro']}"):
                st.write(f"**Data:** {avaliacao['data_avaliacao']}")
                if avaliacao['comentario']:
                    st.write(f"**Comentário:** {avaliacao['comentario']}")
    else:
        st.info("Você ainda não recebeu avaliações.")

def mostrar_pagina_dashboard():
    st.header("📊 Dashboard de Análise")
    
    conn = get_db_connection()
    
    # Métricas principais
    total_livros = pd.read_sql_query('SELECT COUNT(*) as total FROM livros', conn).iloc[0]['total']
    livros_disponiveis = pd.read_sql_query('SELECT COUNT(*) as total FROM livros WHERE disponivel = TRUE', conn).iloc[0]['total']
    doacoes_realizadas = total_livros - livros_disponiveis
    total_usuarios = pd.read_sql_query('SELECT COUNT(*) as total FROM usuarios', conn).iloc[0]['total']
    taxa_sucesso = (doacoes_realizadas / total_livros * 100) if total_livros > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de Livros", total_livros)
    col2.metric("Doações Realizadas", doacoes_realizadas)
    col3.metric("Taxa de Sucesso", f"{taxa_sucesso:.1f}%")
    col4.metric("Usuários Cadastrados", total_usuarios)
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Livros por Gênero")
        generos_df = pd.read_sql_query('SELECT genero, COUNT(*) as count FROM livros GROUP BY genero', conn)
        
        if len(generos_df) > 0:
            fig, ax = plt.subplots()
            generos_df.plot(kind='bar', x='genero', y='count', ax=ax, color='skyblue')
            ax.set_ylabel('Quantidade')
            ax.set_xlabel('Gênero')
            plt.xticks(rotation=45)
            st.pyplot(fig)
        else:
            st.info("Nenhum dado disponível para exibir.")
    
    with col2:
        st.subheader("Status dos Livros")
        status_df = pd.read_sql_query('SELECT disponivel, COUNT(*) as count FROM livros GROUP BY disponivel', conn)
        
        if len(status_df) > 0:
            # Mapear valores booleanos para labels
            status_df['status'] = status_df['disponivel'].apply(lambda x: 'Disponíveis' if x else 'Doados')
            
            fig, ax = plt.subplots()
            status_df.plot(kind='pie', y='count', labels=status_df['status'], autopct='%1.1f%%', 
                          colors=['lightcoral', 'lightgreen'], ax=ax)
            ax.set_ylabel('')
            st.pyplot(fig)
        else:
            st.info("Nenhum dado disponível para exibir.")
    
    # Evolução temporal de doações
    st.subheader("Evolução de Doações ao Longo do Tempo")
    doacoes_tempo_df = pd.read_sql_query('''
        SELECT date(data_cadastro) as data, COUNT(*) as count 
        FROM livros 
        GROUP BY date(data_cadastro)
        ORDER BY data
    ''', conn)
    
    if len(doacoes_tempo_df) > 0:
        fig, ax = plt.subplots()
        doacoes_tempo_df.plot(kind='line', x='data', y='count', ax=ax, marker='o')
        ax.set_ylabel('Livros Cadastrados')
        ax.set_xlabel('Data')
        plt.xticks(rotation=45)
        st.pyplot(fig)
    else:
        st.info("Nenhum dado disponível para exibir.")
    
    # Distribuição de reputação
    st.subheader("Distribuição de Reputação dos Usuários")
    reputacao_df = pd.read_sql_query('SELECT reputacao FROM usuarios', conn)
    
    if len(reputacao_df) > 0:
        fig, ax = plt.subplots()
        ax.hist(reputacao_df['reputacao'], bins=10, color='lightblue', edgecolor='black')
        ax.set_xlabel('Reputação')
        ax.set_ylabel('Número de Usuários')
        ax.set_title('Distribuição de Reputação')
        st.pyplot(fig)
    else:
        st.info("Nenhum dado disponível para exibir.")
    
    conn.close()

def mostrar_pagina_sobre():
    st.header("ℹ️ Sobre o Projeto")
    st.write("""
    Esta plataforma foi desenvolvida como parte de um projeto acadêmico integrando:
    
    - **Análise Exploratória de Dados (AED)**: Análise dos padrões de doação e recepção de livros
    - **Human-Centered Design (HCD)**: Foco na experiência do usuário e solução de problemas reais
    
    ### Funcionalidades implementadas:
    - ✅ Sistema de autenticação de usuários
    - ✅ Cadastro de livros para doação
    - ✅ Busca e filtro de livros disponíveis
    - ✅ Sistema de solicitações e matches
    - ✅ Sistema de mensagens entre usuários
    - ✅ Sistema de avaliações e reputação
    - ✅ Notificações por email
    - ✅ Sistema de recomendações baseado em preferências
    - ✅ Dashboard com análises e visualizações
    - ✅ Geração de relatórios em PDF
    - ✅ Banco de dados SQLite para persistência
    - ✅ Biblioteca digital com fontes confiáveis de livros gratuitos
    
    ### Tecnologias utilizadas:
    - Python
    - Streamlit para interface web
    - SQLite para banco de dados
    - Pandas para análise de dados
    - Matplotlib/Seaborn para visualizações
    - FPDF para geração de relatórios PDF
    """)

# Funções auxiliares
def get_generos_disponiveis():
    """Retorna lista de gêneros disponíveis no banco de dados"""
    conn = get_db_connection()
    generos_df = pd.read_sql_query('SELECT DISTINCT genero FROM livros ORDER BY genero', conn)
    conn.close()
    return generos_df['genero'].tolist() if not generos_df.empty else []

# Executar a aplicação
if __name__ == "__main__":
    # Carregar estilos
    carregar_estilos()
    
    # Verificar autenticação
    autenticado = check_authentication()
    
    # Barra lateral com menu de navegação
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 20px 0;">
            <h1 style="color: white; margin: 0;">📚 LivroSolidário</h1>
            <p style="color: #e0e0e0; margin: 0;">Compartilhando conhecimento</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("---")
        
        if autenticado:
            st.markdown(f'<div style="color: white; padding: 10px; background: rgba(255,255,255,0.1); border-radius: 10px; text-align: center;">👋 Olá, <strong>{st.session_state.usuario_atual}</strong>!</div>', unsafe_allow_html=True)
            
            if st.button("🚪 Sair", use_container_width=True):
                logout_user()
                st.experimental_rerun()
        
        # Menu de navegação ATUALIZADO
        paginas = ["🏠 Início", "🔍 Buscar Livros", "📚 Biblioteca Digital", "📦 Doar Livro"]
        
        if autenticado:
            paginas.extend(["📋 Minhas Solicitações", "✉️ Mensagens", "👤 Minha Conta"])
        
        paginas.extend(["📊 Dashboard", "ℹ️ Sobre"])
        
        if not autenticado:
            paginas.extend(["🔐 Login", "📝 Registrar"])
        
        pagina_selecionada = st.selectbox("Navegação", paginas, label_visibility="collapsed")
    
    # Roteamento para a página selecionada
    if pagina_selecionada == "🏠 Início":
        mostrar_pagina_inicio()
    elif pagina_selecionada == "🔍 Buscar Livros":
        mostrar_pagina_buscar_livros(autenticado)
    elif pagina_selecionada == "📚 Biblioteca Digital":
        mostrar_pagina_biblioteca_digital()
    elif pagina_selecionada == "📦 Doar Livro":
        if autenticado:
            mostrar_pagina_doar_livro()
        else:
            st.warning("🔒 Faça login para doar livros")
            mostrar_pagina_login()
    elif pagina_selecionada == "📋 Minhas Solicitações" and autenticado:
        mostrar_pagina_minhas_solicitacoes()
    elif pagina_selecionada == "✉️ Mensagens" and autenticado:
        mostrar_pagina_mensagens()
    elif pagina_selecionada == "👤 Minha Conta" and autenticado:
        mostrar_pagina_minha_conta()
    elif pagina_selecionada == "📊 Dashboard":
        mostrar_pagina_dashboard()
    elif pagina_selecionada == "ℹ️ Sobre":
        mostrar_pagina_sobre()
    elif pagina_selecionada == "🔐 Login":
        mostrar_pagina_login()
    elif pagina_selecionada == "📝 Registrar":
        mostrar_pagina_registro()