from sqlalchemy import (MetaData, Table, Column, Integer, String, Date, DateTime,
                        Numeric, ForeignKey, UniqueConstraint, CheckConstraint,
                        Index, Boolean, Text, Computed)
from sqlalchemy.schema import CreateTable, CreateIndex
from sqlalchemy.dialects import mysql
from pathlib import Path

meta = MetaData()
dinheiro = Numeric(10, 2)

def tabela(nome, campos, unicos=(), regras=()):
    colunas = [Column("id", Integer, primary_key=True)]
    for chave, tipo in campos.items():
        args = (Integer, ForeignKey(tipo + ".id")) if isinstance(tipo, str) else (tipo,)
        colunas.append(Column(chave.rstrip("?"), *args, nullable=chave.endswith("?")))
    return Table(nome, meta, *colunas,
                 *(UniqueConstraint(*u.split()) for u in unicos),
                 *(CheckConstraint(c) for c in regras),
                 mysql_engine="InnoDB", mysql_charset="utf8mb4")

s = String(140)
edicao = tabela("edicao", dict(slug=s, nome=s, local=s, cidade=s, uf=String(2),
    inicio=DateTime, fim=DateTime, taxa=dinheiro, status=s, historia=Text),
    ["slug"], ["fim > inicio", "taxa >= 0"])
dia = tabela("dia", dict(edicao_id="edicao", data_local=Date, abertura=DateTime,
    encerramento=DateTime), ["edicao_id data_local"], ["encerramento > abertura"])
palco = tabela("palco", dict(edicao_id="edicao", nome=s, papel=s, mapa_url=s),
    ["edicao_id nome"])
artista = tabela("artista", dict(slug=s, nome_artistico=s, foto_url=s, biografia=Text), ["slug"])
apresentacao = tabela("apresentacao", dict(dia_id="dia", palco_id="palco", artista_id="artista",
    inicio=DateTime, fim=DateTime, destaque=Boolean, ordem=Integer), regras=["fim > inicio"])
setor = tabela("setor", dict(palco_id="palco", codigo=String(2), nome=s, descricao=Text,
    ativo=Boolean), ["palco_id codigo"])
capacidade = tabela("capacidade", dict(setor_id="setor", dia_id="dia", limite=Integer),
    ["setor_id dia_id"], ["limite >= 0"])
produto = tabela("produto", dict(setor_id="setor", duracao=s, status=s, rotulo=s),
    ["setor_id rotulo"])
cobertura = tabela("cobertura", dict(produto_id="produto", dia_id="dia"), ["produto_id dia_id"])
lote = tabela("lote", dict(produto_id="produto", numero=Integer, inicio=DateTime, fim=DateTime,
    limite=Integer, status=s), ["produto_id numero"], ["fim > inicio", "limite >= 0"])
oferta = tabela("oferta", dict(lote_id="lote", categoria=s, preco=dinheiro, condicao=s),
    ["lote_id categoria"], ["preco >= 0"])
usuario = tabela("usuario", dict(email=String(190), nome=s, senha_hash=String(255),
    perfil=s, criado_em=DateTime, **{"nascimento?": Date}), ["email"])
recuperacao = tabela("recuperacao", dict(usuario_id="usuario", token_hash=s, expira_em=DateTime,
    **{"usado_em?": DateTime}), ["token_hash"])
pedido = tabela("pedido", dict(usuario_id="usuario", edicao_id="edicao", referencia=s,
    chave_confirmacao=s, taxa_aplicada=dinheiro, status=s, criado_em=DateTime, expira_em=DateTime),
    ["referencia", "usuario_id chave_confirmacao"], ["taxa_aplicada >= 0"])
item = tabela("item_pedido", dict(pedido_id="pedido", oferta_id="oferta", quantidade=Integer,
    preco_unitario=dinheiro, condicao_aplicada=s), ["pedido_id oferta_id"],
    ["quantidade > 0", "preco_unitario >= 0"])
pagamento = tabela("pagamento", dict(pedido_id="pedido", referencia=s, valor=dinheiro,
    resultado=s, criado_em=DateTime, processado_em=DateTime), ["referencia"], ["valor >= 0"])
pagamento.append_column(Column("aprovado", Integer,
    Computed("CASE WHEN resultado = 'aprovado' THEN pedido_id ELSE NULL END"), unique=True))
historico = tabela("historico_pedido", dict(pedido_id="pedido", status=s,
    registrado_em=DateTime, motivo=s))
ingresso = tabela("ingresso", dict(item_pedido_id="item_pedido", codigo=s, sequencia=Integer,
    emitido_em=DateTime), ["codigo", "item_pedido_id sequencia"], ["sequencia > 0"])
entrada = tabela("entrada", dict(ingresso_id="ingresso", dia_id="dia", usuario_id="usuario",
    registrado_em=DateTime), ["ingresso_id dia_id"])
auditoria = tabela("auditoria", dict(usuario_id="usuario", entidade=s, registro_id=Integer,
    acao=s, antes_json=Text, depois_json=Text, motivo=s, registrado_em=DateTime))

for tab, cols in [(pedido,"status expira_em"), (pedido,"usuario_id criado_em"),
                  (apresentacao,"palco_id inicio"), (apresentacao,"artista_id inicio"),
                  (item,"oferta_id pedido_id"), (entrada,"dia_id registrado_em"),
                  (cobertura,"dia_id produto_id")]:
    Index("ix_"+tab.name+"_"+cols.split()[0], *(tab.c[k] for k in cols.split()))

if __name__ == "__main__":
    ddl = []
    for tab in meta.sorted_tables:
        for obj in [CreateTable(tab), *[CreateIndex(i) for i in sorted(tab.indexes, key=lambda i:i.name)]]:
            ddl.append(str(obj.compile(dialect=mysql.dialect())).strip()+";")
    Path("sql/schema.sql").write_text("-- CajuFestival | banco vazio\n"+"\n\n".join(ddl)+"\n", encoding="utf8")
