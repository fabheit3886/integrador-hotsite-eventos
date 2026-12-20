from datetime import datetime, timedelta
from banco import edicao, dia, palco, setor, capacidade, produto, cobertura, lote, oferta, artista, apresentacao

def popular(c):
    base = datetime(2027, 9, 12, 18)
    c.execute(edicao.insert(), dict(id=1, slug='caju-demo', nome='CajuFestival', local='Arena das Dunas',
        cidade='Natal', uf='RN', inicio=base, fim=base+timedelta(hours=58),
        taxa=18, status='publicada', historia='Edição de demonstração'))
    for d in range(3):
        dt = base+timedelta(days=d)
        c.execute(dia.insert(), dict(id=d+1, edicao_id=1, data_local=dt.date(),
            abertura=dt, encerramento=dt+timedelta(hours=10)))
    for i, nome in enumerate(['Dunas','Oásis'], 1):
        c.execute(palco.insert(), dict(id=i, nome=nome, edicao_id=1,
            papel='principal' if i==1 else 'secundário', mapa_url=''))
    for i, (nome, foto) in enumerate(zip(['Alee','L7NNON','Alceu Valença','2ZDINIZZ','Pumapjl','Big Rush'],
            ['alee','l7nnon','alceu','2zdinizz','pumapjl','bigrush'])):
        dt = base + timedelta(days=i%3, hours=4+i//3)
        c.execute(artista.insert(), dict(id=i+1, slug=foto, nome_artistico=nome,
            foto_url='artistas/'+foto+'.png', biografia=''))
        c.execute(apresentacao.insert(), dict(artista_id=i+1, dia_id=i%3+1, palco_id=i//3+1,
            inicio=dt, fim=dt+timedelta(hours=1), destaque=True, ordem=i))
    nomes = ['Pista Premium','Cadeira inferior','Cadeira superior','Setores laterais',
             'Pista Oásis','Área conforto','Mezanino','Setores laterais']
    for i, (nome, valor) in enumerate(zip(nomes,[420,320,220,160,300,240,190,120])):
        c.execute(setor.insert(), dict(id=i+1, palco_id=i//4+1, codigo='0'+str(i%4+1),
            nome=nome, descricao='', ativo=True))
        for d in range(1,4):
            c.execute(capacidade.insert(), dict(setor_id=i+1, dia_id=d, limite=500))
        for j in range(4):
            pid = i*4+j+1
            c.execute(produto.insert(), dict(id=pid, setor_id=i+1, duracao='diaria' if j else 'passe',
                status='publicado', rotulo=f'{11+j} SET' if j else 'Passe 3 dias'))
            for d in ([j] if j else [1,2,3]):
                c.execute(cobertura.insert(), dict(produto_id=pid, dia_id=d))
            for numero in [1,2]:
                lid = 2*pid-2+numero
                c.execute(lote.insert(), dict(id=lid, produto_id=pid, numero=numero,
                    inicio=datetime(2026,1,1), fim=base+timedelta(days=max(0,j-1)),
                    limite=100, status='habilitado'))
                preco = (valor if not j else valor/2)+20*(numero-1)
                for cat, fator, cond in [('Inteira',1,''),('Meia',0.5,'Apresente comprovante'),
                                         ('Social',0.75,'Leve 1 kg de alimento não perecível')]:
                    c.execute(oferta.insert(), dict(lote_id=lid, categoria=cat,
                        preco=preco*fator, condicao=cond))
