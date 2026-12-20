import os
from interface import selecao, validar_cesta
import secrets
from pathlib import Path
from datetime import timedelta
from decimal import Decimal
from flask import Flask, render_template, request, session, redirect, flash, abort, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
import banco as db
from demo import popular
from vendas import agora, catalogo, consulta, reservar, resolver

app = Flask(__name__)
app.config.update(SECRET_KEY=os.getenv('SECRET_KEY') or secrets.token_hex(32),
                  SESSION_COOKIE_SAMESITE='Lax', MAX_CONTENT_LENGTH=32768)
url = os.getenv('DATABASE_URL','sqlite:///caju.db')
engine = create_engine(url, **({} if url.startswith('sqlite') else {'isolation_level':'READ COMMITTED'}))
if engine.dialect.name=='sqlite':
    @event.listens_for(engine,'connect')
    def conectar(conn, record):
        conn.execute('PRAGMA foreign_keys=ON')
        conn.isolation_level=None

    @event.listens_for(engine,'begin')
    def iniciar(conn):
        conn.exec_driver_sql('BEGIN IMMEDIATE')

@app.cli.command('iniciar')
def iniciar_banco():
    db.meta.create_all(engine)
    with engine.begin() as c:
        if not c.execute(select(db.edicao)).first():
            popular(c)

@app.get('/assets/<path:arquivo>')
def assets(arquivo):
    return send_from_directory(Path(app.root_path).parent/'assets',arquivo)

@app.template_filter('brl')
def brl(v):
    return f'R$ {v:.2f}'.replace('.',',')

def usuario(c):
    return c.execute(select(db.usuario).where(db.usuario.c.id==session.get('uid'))).first()

@app.get('/')
@app.get('/<tela>')
def pagina(tela='inicio'):
    if tela not in ('inicio','ingressos','conta','carrinho','mapa','cadastro'):
        abort(404)
    session.setdefault('csrf',secrets.token_hex(16))
    session.setdefault('chave',secrets.token_hex(16))
    with engine.begin() as c:
        u = usuario(c)
        op,_,_ = catalogo(c,agora())
        taxa, inicio = c.execute(select(db.edicao.c.taxa,db.edicao.c.inicio).where(db.edicao.c.id==1)).one()
        agenda = consulta(c, """SELECT a.nome_artistico, a.foto_url, p.nome, ap.inicio
            FROM apresentacao ap JOIN artista a ON a.id=ap.artista_id
            JOIN palco p ON p.id=ap.palco_id WHERE p.edicao_id=1 ORDER BY ap.ordem""")
        pedidos = []
        if u and tela=='conta':
            for p in c.execute(select(db.pedido).where(db.pedido.c.usuario_id==u.id).order_by(db.pedido.c.id.desc())):
                itens=consulta(c,"""SELECT i.*, s.nome, pa.nome AS palco, pr.rotulo, o.categoria
                    FROM item_pedido i JOIN oferta o ON i.oferta_id=o.id JOIN lote l ON l.id=o.lote_id
                    JOIN produto pr ON pr.id=l.produto_id JOIN setor s ON s.id=pr.setor_id
                    JOIN palco pa ON pa.id=s.palco_id WHERE i.pedido_id=:pid""",pid=p.id)
                codigos=consulta(c,"""SELECT g.codigo,g.item_pedido_id FROM ingresso g
                    JOIN item_pedido i ON i.id=g.item_pedido_id WHERE i.pedido_id=:pid""",pid=p.id)
                estado='expirado' if p.status=='pendente' and p.expira_em<=agora() else p.status
                total=sum(Decimal(str(i.preco_unitario))*i.quantidade for i in itens)+p.taxa_aplicada
                pedidos.append((p,estado,itens,codigos,total,p.expira_em-timedelta(hours=3)))
        cesta=session.get('cesta',{})
        subtotal=sum((q*Decimal(v) for q,v in cesta.values()),Decimal(0))
        dados = selecao(c, op, request.args) if tela in ('mapa','ingressos') else {}
        return render_template('index.html',tela=tela,u=u,op=op,taxa=taxa,cesta=cesta,
            subtotal=subtotal,agenda=agenda,inicio=inicio.isoformat(),pedidos=pedidos, cesta_valida=validar_cesta(op,cesta), **dados)

@app.post('/acao/<acao>')
def mudar(acao):
    f=request.form
    if not session.get('csrf') or not secrets.compare_digest(session['csrf'],f.get('csrf','')):
        abort(400)
    alvo='/carrinho' if acao in ('adicionar','remover','reservar','quantidade') else '/conta'
    try:
        with engine.begin() as c:
            if acao in ('entrar','cadastrar'):
                email=f['email'].strip().lower()
                senha=f['senha']
                if '@' not in email or len(email)>190 or not 8<=len(senha)<=128:
                    raise ValueError('Confira o e-mail e a senha (8 a 128 caracteres).')
                if acao=='cadastrar':
                    nome=f['nome'].strip()
                    if not 1<=len(nome)<=140:
                        raise ValueError('Informe seu nome.')
                    uid=c.execute(db.usuario.insert().values(email=email,nome=nome,
                        senha_hash=generate_password_hash(senha),perfil='comprador',
                        criado_em=agora())).inserted_primary_key[0]
                else:
                    u=c.execute(select(db.usuario).where(db.usuario.c.email==email)).first()
                    if not u or not check_password_hash(u.senha_hash,senha):
                        raise ValueError('E-mail ou senha incorretos.')
                    uid=u.id
                session.update(uid=uid,csrf=secrets.token_hex(16))
                if session.get('cesta'):
                    alvo='/carrinho'
            elif acao=='sair':
                session.clear()
                alvo='/'
            elif acao in ('adicionar','remover','quantidade'):
                cesta=session.get('cesta',{})
                oid=str(int(f['oferta']))
                if acao=='remover':
                    cesta.pop(oid,None)
                else:
                    a=catalogo(c,agora())[0].get(int(oid))
                    q=int(f['quantidade'])
                    anterior=cesta.get(oid,[0,None])
                    if acao=='quantidade' and oid not in cesta:
                        raise ValueError('Item indisponível.')
                    unidades = q if acao=='quantidade' else q+anterior[0]
                    if not a or q<1 or unidades>a['saldo'] or (oid not in cesta and len(cesta)>=32):
                        raise ValueError('Verifique a disponibilidade e a quantidade.')
                    if anterior[0] and Decimal(anterior[1])!=a['preco']:
                        raise ValueError('Preço alterado. Remova o item anterior.')
                    cesta[oid]=[unidades,str(a['preco'])]
                session.update(cesta=cesta,chave=secrets.token_hex(16))
            elif not usuario(c):
                return redirect('/conta')
            elif acao=='editar':
                nome, email = f['nome'].strip(), f['email'].strip().lower()
                if not 1<=len(nome)<=140 or '@' not in email or len(email)>190:
                    raise ValueError('Confira nome e e-mail.')
                c.execute(db.usuario.update().where(db.usuario.c.id==session['uid']).values(nome=nome,email=email))
                flash('Perfil atualizado.')
            elif acao=='reservar':
                if f['chave']!=session.get('chave'):
                    raise ValueError('Revise o carrinho atualizado.')
                reservar(c,session['uid'],f['chave'],session.get('cesta',{}))
                alvo='/conta'
            elif acao=='pagamento':
                status=resolver(c,session['uid'],int(f['pedido']),f['resultado'])
                flash('Resultado da simulação — '+status)
            else:
                abort(404)
        if acao=='reservar':
            session.pop('cesta',None)
            session.pop('chave',None)
    except ValueError as erro:
        flash('Confira os campos numéricos.' if 'invalid literal' in str(erro) else str(erro))
    except IntegrityError:
        flash('Não foi possível concluir. Confira se o e-mail já está cadastrado.')
    return redirect('/conta?aba=pedidos' if acao=='pagamento' and session.get('uid') else alvo)
