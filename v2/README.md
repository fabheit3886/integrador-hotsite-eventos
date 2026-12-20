# CajuFestival · Aplicação v2

Primeira entrega funcional do [modelo do festival](../docs/README.md). O hotsite do primeiro ano segue na raiz. Execute a partir desta pasta, mantendo o diretório de imagens original em ../assets.

## Executar no Windows com Python 3.12

Na raiz da cópia local, com a branch feat/caju-v2 selecionada, use o PowerShell.

```powershell
cd v2
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app app iniciar
.venv\Scripts\python.exe -m flask --app app run
```

Abra http://127.0.0.1:5000. Por padrão o banco local é caju.db (SQLite). Em Linux use python3 e .venv/bin/python. O segredo de sessão é temporário. Para manter sessões após reiniciar, defina SECRET_KEY no ambiente com um valor aleatório privado.

## MariaDB no XAMPP ou MySQL

Inicie o serviço MySQL e crie um banco vazio chamado caju_v2 com utf8mb4 e um usuário exclusivo com acesso a ele. Antes dos dois comandos Flask, defina a conexão na mesma janela, substituindo as credenciais de exemplo. Codifique caracteres especiais da senha para URL.

```powershell
$env:DATABASE_URL = "mysql+pymysql://usuario:senha@127.0.0.1:3306/caju_v2?charset=utf8mb4"
```

O comando iniciar cria tabelas ausentes e inclui a edição de demonstração quando não há edição cadastrada. Como alternativa, importe [schema.sql](sql/schema.sql) uma vez em um banco vazio antes de iniciar. O script contém apenas a estrutura. Para regenerá-lo execute python banco.py dentro de v2. Alterações futuras em tabelas existentes exigirão migrações. A demonstração usa edição 1 e datas em setembro de 2027.

## Organização

| Arquivo | Função |
|---|---|
| app.py | Rotas Flask, autenticação, carrinho em sessão e renderização Jinja |
| banco.py | Modelo físico com SQLAlchemy Core, índices e restrições |
| demo.py | Dois palcos, seis artistas, oito setores, 32 produtos, 64 lotes e 192 ofertas |
| vendas.py | Disponibilidade por data e lote, reserva, simulação e emissão |
| templates e static | HTML renderizado no servidor e CSS responsivo |
| test_fluxo.py | Testes isolados em SQLite temporário |

A aplicação usa uma transação por operação. No MySQL a reserva bloqueia a linha da edição até confirmar ou desfazer a operação. É uma escolha conservadora para o volume do projeto escolar. SQLite serializa gravações por BEGIN IMMEDIATE. Não há transação aberta durante a espera pelo pagamento.

## Roteiro de validação

1. Abra Ingressos, escolha Pista Premium, passe e inteira. Verifique R$ 420 mais R$ 18.
2. Inclua uma diária de outro setor e confira a cobrança única da taxa.
3. Crie uma conta com dados fictícios, confirme a reserva e simule recusa, depois aprovação. Verifique os códigos na conta.
4. Faça uma nova reserva e simule expiração ou cancelamento. Nenhum código deve aparecer para essa compra.
5. Execute python -m unittest -v para os testes automatizados.

## Limites desta entrega

Protótipo acadêmico local. A edição, horários, limites, preços e condições são ilustrativos. O segundo lote acrescenta R$ 20 à inteira. Não há cobrança real. A interface inicial não cobre todas as telas do Figma. Faltam mapa interativo, edição de perfil, recuperação de senha, gestão administrativa, validação na portaria e testes em MariaDB/MySQL. Não publicar com o servidor de desenvolvimento.
