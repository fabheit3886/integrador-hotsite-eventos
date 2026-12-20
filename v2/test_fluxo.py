import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import select, func

tmp = tempfile.TemporaryDirectory()
os.environ['DATABASE_URL']='sqlite:///'+tmp.name+'/teste.db'
from app import app, engine, iniciar_banco
from vendas import reservar, resolver, agora
import banco as db

class Fluxo(unittest.TestCase):
    def setUp(self):
        db.meta.drop_all(engine)
        assert app.test_cli_runner().invoke(args=["iniciar"]).exit_code==0
        app.testing = True
        self.client = app.test_client()
        self.client.get('/')
        self.post('cadastrar', nome='Visitante', email='teste@example.com',senha='teste12345')

    def post(self,rota,**dados):
        with self.client.session_transaction() as s:
            dados['csrf']=s['csrf']
        return self.client.post('/acao/'+rota,data=dados,follow_redirects=True).get_data(as_text=True)

    def test_compra(self):
        self.assertIn('R$ 438,00',self.post('adicionar',oferta=1,quantidade=1))
        with self.client.session_transaction() as s:
            chave=s['chave']
        self.assertIn('PENDENTE',self.post('reservar',chave=chave))
        self.assertIn('recusado',self.post('pagamento',pedido=1,resultado='recusar'))
        for _ in range(2):
            self.assertIn('Ingresso de demonstração',self.post('pagamento',pedido=1,resultado='aprovar'))
        with engine.begin() as c:
            self.assertEqual(c.scalar(select(func.count()).select_from(db.ingresso)),1)
            self.assertRaises(ValueError,resolver,c,2,1,'aprovar')
            self.assertEqual(reservar(c,1,chave,{}),1)

    def test_limite_misto(self):
        with engine.begin() as c:
            c.execute(db.capacidade.update().where(db.capacidade.c.dia_id==2).values(limite=2))
            self.assertRaises(ValueError,reservar,c,1,'x',{'1':[1,'420'],'13':[2,'210']})
            pid=reservar(c,1,'y',{'1':[2,'420']})
            self.assertEqual(resolver(c,1,pid,'expirar'),'expirado')
            self.assertEqual(resolver(c,1,pid,'aprovar'),'expirado')
            self.assertTrue(reservar(c,1,'z',{'13':[2,'210']}))

    def test_concorrencia(self):
        with engine.begin() as c:
            c.execute(db.capacidade.update().values(limite=1))
        def tentar(oid):
            try:
                with engine.begin() as c:
                    reservar(c,1,oid,{oid:[1,'420' if oid=='1' else '210']})
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(tentar,['1','7'])),1)

    def test_lote(self):
        with engine.begin() as c:
            c.execute(db.lote.update().where(db.lote.c.id==1).values(limite=1))
            reservar(c,1,'a',{'1':[1,'420']})
            self.assertRaises(ValueError,reservar,c,1,'b',{'1':[1,'420']})
            self.assertTrue(reservar(c,1,'c',{'4':[1,'440']}))

    def test_csrf(self):
        self.assertEqual(self.client.post('/acao/sair').status_code,400)
