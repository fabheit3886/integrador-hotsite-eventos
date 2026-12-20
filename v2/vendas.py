from collections import Counter
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from secrets import token_hex
from sqlalchemy import select, text
import banco as db

def agora():
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)

def consulta(c, sql, **kw):
    return c.execute(text(sql), kw).mappings().all()

def catalogo(c, dt):
    # Uma reserva válida consome cota comercial e cada data da cobertura.
    usados, cotas, dias = Counter(), Counter(), {}
    for a in consulta(c, "SELECT produto_id, dia_id FROM cobertura"):
        dias.setdefault(a.produto_id, []).append(a.dia_id)
    saldos = {(a.setor_id,a.dia_id): a.limite for a in consulta(c,"SELECT * FROM capacidade")}
    for a in consulta(c, """
        SELECT l.id, l.produto_id, p.setor_id, i.quantidade
        FROM item_pedido i JOIN pedido pe ON pe.id=i.pedido_id
        JOIN oferta o ON o.id=i.oferta_id JOIN lote l ON l.id=o.lote_id
        JOIN produto p ON p.id=l.produto_id
        WHERE pe.status='pago' OR (pe.status='pendente' AND pe.expira_em>:dt)
    """, dt=dt):
        cotas[a.id] += a.quantidade
        for d in dias[a.produto_id]:
            usados[a.setor_id,d] += a.quantidade
    ativos, opcoes = {}, {}
    for a in consulta(c, """
        SELECT o.*, l.numero, l.limite, p.id AS pid, p.rotulo, s.id AS sid,
               s.nome AS setor, pa.nome AS palco
        FROM oferta o JOIN lote l ON l.id=o.lote_id JOIN produto p ON p.id=l.produto_id
        JOIN setor s ON s.id=p.setor_id JOIN palco pa ON pa.id=s.palco_id
        WHERE pa.edicao_id=1 AND s.ativo=1 AND p.status='publicado'
        AND l.status='habilitado' AND l.inicio<=:dt AND l.fim>:dt
        ORDER BY s.id,p.id,l.numero,o.id
    """, dt=dt):
        livre = a.limite-cotas[a.lote_id]
        if livre<=0 or ativos.setdefault(a.pid,a.lote_id)!=a.lote_id:
            continue
        chaves = [(a.sid,d) for d in dias[a.pid]]
        opcoes[a.id] = dict(a, preco=Decimal(str(a.preco)), cota=livre, chaves=chaves,
            saldo=min(livre,*(saldos.get(k,0)-usados[k] for k in chaves)))
    return opcoes, saldos, usados

def reservar(c, uid, chave, carrinho):
    # Serialização simples por edição no MVP. SQLite usa BEGIN IMMEDIATE.
    ed = c.execute(select(db.edicao).where(db.edicao.c.id==1).with_for_update()).one()
    anterior = c.execute(select(db.pedido).where(db.pedido.c.usuario_id==uid,
        db.pedido.c.chave_confirmacao==chave)).first()
    if anterior:
        return anterior.id
    if not carrinho or ed.status!='publicada':
        raise ValueError('Confira seu carrinho.')
    dt = agora()
    op, saldos, usados = catalogo(c,dt)
    cotas = Counter()
    itens = []
    for oid, (q, preco) in carrinho.items():
        a = op.get(int(oid))
        if not a or q<1 or a['preco']!=Decimal(preco):
            raise ValueError('Oferta alterada. Remova o item e escolha novamente.')
        cotas[a['lote_id']] += q
        usados.update({k:q for k in a['chaves']})
        if cotas[a['lote_id']]>a['cota'] or any(usados[k]>saldos[k] for k in a['chaves']):
            raise ValueError('Vagas insuficientes para as datas selecionadas.')
        itens.append(dict(oferta_id=int(oid),quantidade=q,preco_unitario=a['preco'],
                          condicao_aplicada=a['condicao']))
    pid = c.execute(db.pedido.insert().values(usuario_id=uid, edicao_id=1,
        referencia=token_hex(6), chave_confirmacao=chave, taxa_aplicada=ed.taxa,
        status='pendente', criado_em=dt, expira_em=dt+timedelta(minutes=15))).inserted_primary_key[0]
    c.execute(db.item.insert(), [dict(i,pedido_id=pid) for i in itens])
    registrar(c,pid,'pendente',dt)
    return pid

def registrar(c,pid,status,dt):
    c.execute(db.historico.insert().values(pedido_id=pid,status=status,registrado_em=dt,motivo='Simulação'))

def resolver(c,uid,pid,acao):
    if acao not in ('aprovar','recusar','cancelar','expirar'):
        raise ValueError('Ação inválida.')
    p = c.execute(select(db.pedido).where(db.pedido.c.id==pid,
        db.pedido.c.usuario_id==uid).with_for_update()).first()
    if not p:
        raise ValueError('Pedido indisponível.')
    if p.status!='pendente':
        return p.status
    dt = agora()
    itens = c.execute(select(db.item).where(db.item.c.pedido_id==pid)).all()
    total = sum(i.quantidade*i.preco_unitario for i in itens)+p.taxa_aplicada
    vencido = dt>=p.expira_em or acao=='expirar'
    if acao in ('aprovar','recusar'):
        c.execute(db.pagamento.insert().values(pedido_id=pid,referencia=token_hex(12),
            valor=total,resultado='tardia' if vencido else ('aprovado' if acao=='aprovar' else 'recusado'),
            criado_em=dt,processado_em=dt))
    if vencido:
        status='expirado'
    elif acao=='recusar':
        return 'recusado'
    elif acao=='cancelar':
        status='cancelado'
    else:
        status='pago'
        for i in itens:
            c.execute(db.ingresso.insert(), [dict(item_pedido_id=i.id,codigo=token_hex(12),
                sequencia=j+1,emitido_em=dt) for j in range(i.quantidade)])
    c.execute(db.pedido.update().where(db.pedido.c.id==pid).values(status=status))
    registrar(c,pid,status,dt)
    return status
