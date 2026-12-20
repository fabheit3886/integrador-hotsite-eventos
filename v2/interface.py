"""Modelo de apresentação compartilhado por mapa, seleção de ingresso e carrinho."""
from decimal import Decimal
from vendas import consulta

PALCOS = {'dunas': 'Dunas', 'oasis': 'Oásis'}
LEGENDAS = {
    'dunas': ['Na frente do palco, no gramado.', 'Assento perto da pista.',
              'Vista panorâmica da arena.', 'Vista lateral do palco principal.'],
    'oasis': ['Em pé, junto ao palco.', 'Mais espaço para circular.',
              'Vista elevada dos shows.', 'Acesso pelas laterais do palco.']
}
CORES = ['#f1ab4e', '#eb807a', '#b5a2ea', '#ffecad']

def selecao(c, op, args):
    palco = args.get('palco', 'dunas')
    if palco not in PALCOS:
        palco = 'dunas'
    setores = []
    for s in consulta(c, """SELECT s.* FROM setor s JOIN palco p ON p.id=s.palco_id
            WHERE p.edicao_id=1 AND p.nome=:nome AND s.ativo=1 ORDER BY s.codigo""", nome=PALCOS[palco]):
        ofertas = [a for a in op.values() if a['sid']==s.id and a['saldo']>0]
        duracoes = {}
        for a in ofertas:
            duracoes.setdefault(a['rotulo'], []).append(a)
        idx = int(s.codigo)-1
        setores.append(dict(s, cor=CORES[idx%4], texto=s.descricao or LEGENDAS[palco][idx%4],
                            duracoes=duracoes, inicial=ofertas[0] if ofertas else None))
    atual = next((s for s in setores if s['codigo']==args.get('setor')), None)
    if not atual:
        atual = next((s for s in setores if s['inicial']), setores[0] if setores else None)
    grupo = []
    if atual and atual['duracoes']:
        grupo = atual['duracoes'].get(args.get('duracao')) or next(iter(atual['duracoes'].values()))
    oferta = next((a for a in grupo if a['categoria']==args.get('categoria')),grupo[0] if grupo else None)
    return dict(palco=palco,nome_palco=PALCOS[palco],setores=setores,atual=atual,
                grupo=grupo,oferta=oferta, etapa=args.get('etapa')=='opcoes')

def validar_cesta(op, cesta):
    return all(int(k) in op and op[int(k)]['preco']==Decimal(v) and q<=op[int(k)]['saldo']
               for k,(q,v) in cesta.items())
