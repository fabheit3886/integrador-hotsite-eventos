# CajuFestival · Requisitos e modelagem de dados

Versão 0.1 para revisão da equipe. O objetivo é ligar a programação à venda de ingressos sem repetir horários, preços e saldos em cada tela.

[Line-up Dunas](https://www.figma.com/design/CYwE9Gmi7VeJGqB2boibiY/Caju?node-id=20602-69) · [Mapa Oásis](https://www.figma.com/design/CYwE9Gmi7VeJGqB2boibiY/Caju?node-id=20603-195) · [Ingressos](https://www.figma.com/design/CYwE9Gmi7VeJGqB2boibiY/Caju?node-id=20603-369) · [Carrinho](https://www.figma.com/design/CYwE9Gmi7VeJGqB2boibiY/Caju?node-id=20603-494)

## 1. Escopo e requisitos

A página inicial e a página de ingressos do repositório apresentam conteúdo em HTML. O redesign traz dois palcos, oito opções de setor, resumo do pedido e entrada na conta. As funcionalidades de persistência, gestão e emissão abaixo são propostas para a próxima versão.

| ID | Quem | Ação e critério de aceite |
|---|---|---|
| RF01 | Visitante | Consultar a edição publicada, com local, período e história das anteriores. A contagem termina ao começar o evento. |
| RF02 | Visitante | Alternar palcos. Dunas destaca um artista por slide e Oásis agrupa três por vez. Cada apresentação aparece apenas no palco agendado. |
| RF03 | Visitante | Selecionar o setor no mapa e abrir o mesmo setor em ingressos. Trocar o palco limpa a seleção anterior. |
| RF04 | Visitante | Ver preço, descrição, disponibilidade e taxa antes de adicionar. Setor esgotado permanece visível com compra desativada. |
| RF05 | Visitante | Adicionar, remover ou alterar quantidades. O carrinho vazio não contém ingresso pré-selecionado. |
| RF06 | Comprador | Criar conta ou entrar sem perder a seleção. Se o preço mudou, exigir nova confirmação antes de reservar. |
| RF07 | Comprador | Revisar o pedido e acompanhar pagamento simulado. Apenas a aprovação gera um ingresso por unidade. |
| RF08 | Comprador | Consultar apenas seus pedidos e ingressos, mesmo acessando um endereço direto. |
| RF09 | Organização | Cadastrar edições, palcos, setores, artistas e apresentações. Impedir sobreposição de shows no mesmo palco e do mesmo artista. |
| RF10 | Organização | Consultar vendas e vagas por edição, palco e setor. Impedir redução de capacidade abaixo do total comprometido. |

**Qualidade.** Navegação por teclado com foco visível. Mapas com lista textual equivalente e identificação por número, além da cor. Preservar o histórico de venda ao alterar preços. Testar duas compras concorrentes para a última vaga. Registrar mudanças de estado com horário e identificador do pedido.

## 2. Catálogo de referência

Os números são locais a cada palco. O setor 04 existe nos dois mapas e tem preços e saldos independentes. Os valores vêm do redesign e servem como dados de teste.

| Código | Dunas · principal | Valor | Oásis · secundário | Valor |
|---|---|---:|---|---:|
| 01 | Pista Premium | R$ 420 | Pista Oásis | R$ 300 |
| 02 | Cadeira inferior | R$ 320 | Área conforto | R$ 240 |
| 03 | Cadeira superior | R$ 220 | Mezanino | R$ 190 |
| 04 | Setores laterais | R$ 160 | Setores laterais | R$ 120 |

### Hipóteses para validar antes do banco físico

| Tema | Proposta inicial | O que muda se a regra for outra |
|---|---|---|
| Validade | Um ingresso cobre os três dias em um setor de um palco. | Venda diária exige datas de acesso e controle de capacidade por dia. Um passe geral precisa reservar todas as áreas abrangidas. |
| Tarifa | R$ 18 por pedido. O protótipo de uma unidade não define a regra para várias. | Se for por unidade, registrar a tarifa no item e multiplicar pela quantidade. |
| Lugares | Venda por capacidade. Os textos antigos mencionam cadeiras numeradas. | Se houver escolha de lugar, incluir assento e reserva exclusiva por assento antes de abrir vendas. |
| Carrinho | Uma edição por pedido, com vários setores. Carrinho anônimo fica na sessão até a identificação. | Se for necessário recuperar em outro aparelho, persistir carrinho e itens por usuário. |
| Pagamento | Simulado para uso acadêmico, com reserva de 15 minutos a validar. | Integração real, estorno e transferência exigem regras próprias. |

Capacidades, horários, ano da edição e planta definitiva aguardam confirmação. Não inferir lotação pelo tamanho dos desenhos. Meia-entrada, lotes e descontos ficam pendentes de definição.

## 3. Modelo conceitual

Uma edição representa uma realização do festival. Cada palco pertence àquela edição. A apresentação resolve a relação muitos para muitos entre palco e artista, guardando o horário. O item de pedido resolve a relação entre pedido e setor, preservando as condições da compra.

```mermaid
erDiagram
  EDICAO ||--o{ PALCO : organiza
  PALCO ||--o{ SETOR : possui
  PALCO ||--o{ APRESENTACAO : recebe
  ARTISTA ||--o{ APRESENTACAO : realiza
  EDICAO ||--o{ PEDIDO : agrupa
  USUARIO ||--o{ PEDIDO : faz
  PEDIDO ||--|{ ITEM_PEDIDO : contem
  SETOR ||--o{ ITEM_PEDIDO : identifica
  PEDIDO ||--o{ PAGAMENTO : registra
  ITEM_PEDIDO ||--o{ INGRESSO : gera
  PEDIDO ||--|{ HISTORICO_PEDIDO : acumula
```

Cada pedido nasce com pelo menos um item e um registro de criação. Pode haver várias tentativas de pagamento e no máximo uma aprovação. Um item ainda sem pagamento tem zero ingressos. Após aprovação, o total emitido deve igualar a quantidade comprada.

## 4. Modelo relacional e dicionário

Proposta para MySQL ou MariaDB com InnoDB. PK indica chave primária, FK indica chave estrangeira e UQ indica unicidade. Cada id é BIGINT sem sinal, assim como a FK correspondente. Valores monetários em DECIMAL(10,2), datas com hora em DATETIME armazenadas em UTC e exibidas em America/Fortaleza. Textos em utf8mb4. Campos obrigatórios, exceto os marcados com ?.

| Tabela | Chaves e relacionamentos | Demais campos |
|---|---|---|
| edicao | id PK, slug UQ | nome, local, cidade, uf, inicio, fim, status, taxa, historia? |
| palco | id PK, edicao_id FK → edicao, UQ(edicao_id, nome) | nome, papel, mapa_url? |
| artista | id PK, slug UQ | nome_artistico, foto_url?, biografia? |
| apresentacao | id PK, palco_id FK → palco, artista_id FK → artista | inicio, fim, destaque, ordem_exibicao |
| setor | id PK, palco_id FK → palco, UQ(palco_id, codigo) | codigo CHAR(2), nome, descricao, capacidade INT, preco, ativo |
| usuario | id PK, email UQ | nome, senha_hash, nascimento?, perfil, criado_em |
| pedido | id PK, usuario_id FK → usuario, edicao_id FK → edicao | status, taxa_aplicada, criado_em, expira_em |
| item_pedido | id PK, pedido_id FK → pedido, setor_id FK → setor, UQ(pedido_id, setor_id) | quantidade INT, preco_unitario |
| pagamento | id PK, pedido_id FK → pedido, referencia UQ | valor, status, criado_em, processado_em? |
| ingresso | id PK, item_pedido_id FK → item_pedido, codigo UQ, UQ(item_pedido_id, sequencia) | sequencia INT, status, emitido_em |
| historico_pedido | id PK, pedido_id FK → pedido | status, registrado_em, motivo? |

### Restrições e consultas

- Valores e capacidade não negativos, quantidade positiva, fim posterior ao início. Apresentações dentro da edição. Validar conflitos de intervalos ao editar a agenda.
- Publicar apenas com um palco principal. O papel do palco define a apresentação visual. Não gravar HTML dos slides.
- Validar que todos os setores pertencem à edição do pedido pela relação setor → palco → edição. Uma FK isolada de setor não garante isso.
- Manter os preços dos itens e a taxa congelados na criação do pedido. Total = soma de quantidade × preço unitário + taxa aplicada. Não recalcular pelo catálogo.
- Usar perfis comprador e organizador. Não guardar senha em texto puro nem dados de cartão. Desativar setores com histórico em vez de apagá-los.
- Indexar apresentação por (palco_id, inicio) e (artista_id, inicio), pedido por (usuario_id, criado_em) e (status, expira_em), item por (setor_id, pedido_id).
- Para o relatório de vendas, somar itens de pedidos pagos agrupados por setor. Somar taxas uma vez por pedido. Juntar diretamente tentativas de pagamento e ingressos pode duplicar a receita.

## 5. Fluxo de reserva e compra

```mermaid
stateDiagram-v2
  [*] --> Carrinho
  Carrinho --> Revisao : entrar ou criar conta
  Revisao --> Carrinho : ajustar seleção
  Revisao --> Pendente : reservar vagas
  Pendente --> Pendente : tentativa recusada dentro do prazo
  Pendente --> Pago : aprovação válida
  Pendente --> Expirado : prazo encerrado
  Pendente --> Cancelado : desistência
  Pago --> [*] : emitir ingressos
  Expirado --> [*]
  Cancelado --> [*]
```

Carrinho e revisão são estados da interface. O pedido persistido começa em pendente. Cada tentativa registra o próprio resultado, inclusive recusa.

1. Ao confirmar, iniciar transação e bloquear as linhas dos setores em ordem crescente de id. Revalidar preço, edição e disponibilidade de todos os itens.
2. Vagas livres = capacidade − unidades pagas − unidades pendentes ainda no prazo. Carrinho sem confirmação não bloqueia vaga. Se faltar um setor, desfazer toda a reserva.
3. Gravar pedido, itens e histórico juntos. Encerrar a transação antes de esperar o pagamento.
4. Na aprovação, bloquear os mesmos setores e o pedido, conferir referência, prazo, estado e valor. Gravar pagamento aprovado, mudança de estado, histórico e ingressos na mesma transação. Uma repetição da confirmação devolve o resultado anterior.
5. Cancelamento ou expiração libera a reserva uma única vez. Uma aprovação tardia exige reconciliação e não pode gerar ingresso automaticamente.

## 6. Casos de teste para a implementação

| Cenário | Resultado esperado |
|---|---|
| Selecionar 04 no Oásis e depois abrir Dunas | Não levar o valor de R$ 120 para o setor de R$ 160. |
| Comprar duas pistas Oásis | R$ 600 + R$ 18 = R$ 618 e dois códigos diferentes após aprovação. |
| Comprar uma pista Premium e um mezanino da mesma edição | R$ 420 + R$ 190 + R$ 18 = R$ 628. Uma taxa e dois setores debitados. |
| Mudar o preço após a compra | Histórico mantém o preço original. |
| Dois compradores tentam reservar a última vaga | Apenas uma reserva é confirmada. |
| Repetir a aprovação do mesmo pagamento | Nenhum ingresso ou pagamento aprovado em duplicidade. |
| Abrir pedido de outra pessoa | Acesso negado. |
| Show termina às 20h e outro começa às 20h no mesmo palco | Permitido. Início às 19h59 deve ser rejeitado. |

## 7. Ordem de trabalho

Primeiro validar validade, tarifa e assentos. Depois definir dados de teste e revisar o modelo físico com as restrições escolhidas. Em seguida preparar o banco de desenvolvimento, testar reservas concorrentes e só então integrar as telas. Esta versão documenta a proposta e não executa migrações.
