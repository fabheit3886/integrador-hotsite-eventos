# CajuFestival · Requisitos e modelagem de dados

Versão 0.2 para revisão da equipe. O objetivo é ligar a programação à venda de ingressos sem repetir horários, preços e saldos em cada tela.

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
| RF11 | Visitante | Escolher diária com data ou passe dos três dias. Mostrar as datas cobertas e recalcular as opções quando o setor mudar. |
| RF12 | Visitante | Comparar inteira, meia e social no lote vigente. Exibir preço final e condição de acesso de cada opção antes da inclusão. |
| RF13 | Comprador | Ver prazo da reserva, cancelar enquanto pendente e repetir pagamento recusado dentro do prazo. Exibir claramente que se trata de simulação. |
| RF14 | Comprador | Consultar código, setor, categoria e datas válidas de cada ingresso. Distinguir dias disponíveis dos já usados. |
| RF15 | Administrador | Configurar calendário, capacidade por setor e dia, produtos, lotes, limites, preços e condições. Bloquear publicação incompleta. |
| RF16 | Administrador | Pausar vendas, pesquisar pedido por referência e consultar transições. Registrar autor, data e motivo de alterações administrativas. |
| RF17 | Administrador | Filtrar o painel por edição, dia, palco, setor, lote e categoria. Separar ingressos vendidos, vagas comprometidas, entradas realizadas e receita simulada. |
| RF18 | Administrador | Simular leitura de ingresso, conferir condição da categoria e registrar somente entradas autorizadas. |
| RF19 | Usuário | Encerrar sessão e recuperar acesso com link temporário de uso único. Cadastro público cria somente compradores. |

**Qualidade.** Navegação por teclado com foco visível. Mapas com lista textual equivalente e identificação por número, além da cor. Preservar o histórico de venda ao alterar preços. Testar duas compras concorrentes para a última vaga. Registrar mudanças de estado com horário e identificador do pedido.

## 2. Catálogo de referência

Os números são locais a cada palco. O setor 04 existe nos dois mapas e tem preços e saldos independentes. Os valores vêm do redesign e servem como dados de teste.

| Código | Dunas · principal | Valor | Oásis · secundário | Valor |
|---|---|---:|---|---:|
| 01 | Pista Premium | R$ 420 | Pista Oásis | R$ 300 |
| 02 | Cadeira inferior | R$ 320 | Área conforto | R$ 240 |
| 03 | Cadeira superior | R$ 220 | Mezanino | R$ 190 |
| 04 | Setores laterais | R$ 160 | Setores laterais | R$ 120 |


## 3. Regras de negócio

**Decisões confirmadas.** Diárias e passe de três dias, inteira, meia e social, venda por lotes, escolha por setor sem cadeira marcada, painel administrativo e pagamento exclusivamente simulado.

**Premissas revisáveis.** Cada produto vale para um setor de um palco. Um passe dá uma entrada por dia. Reserva de 15 minutos, taxa de R$ 18 por pedido, uma edição por carrinho e uma cota de lote compartilhada pelas três categorias. São propostas para a primeira versão. Os valores da tabela anterior são referências visuais. Ainda faltam preços por duração e lote, capacidades, calendário definitivo, critérios de meia e contrapartida social.

### Catálogo e agenda

- **RN01.** Uma edição publicada tem três datas distintas, um palco principal e o secundário. Código do setor é único dentro do palco. O número 04 isolado nunca identifica um setor.
- **RN02.** Uma apresentação pertence ao dia e ao palco da mesma edição. Início menor que fim, dentro da janela operacional do dia, inclusive quando atravessa a meia-noite. Impedir intervalos simultâneos do mesmo artista ou palco. Shows consecutivos podem compartilhar o instante de término e início.
- **RN03.** Cada setor pode oferecer três diárias e um passe. A diária referencia um dia e o passe cobre todos os dias da edição. Datas e vínculos ficam imutáveis após a primeira reserva. O mapa e a lista usam o mesmo identificador.

### Preço, lotes e benefícios

- **RN04.** Cada produto tem lotes numerados. Escolher o primeiro em ordem crescente dentro da janela de venda, habilitado e com saldo. Uma pausa do produto bloqueia todos os lotes. Encerrar vendas até a abertura do primeiro dia coberto. Usar início inclusivo e fim exclusivo.
- **RN05.** Cada lote possui limite próprio de unidades e três ofertas, uma por categoria. Inteira usa o preço-base, meia usa metade com arredondamento comercial para centavos e social usa preço configurado. Exigir condição de comprovação para meia e social antes da publicação. Uma unidade recebe uma única categoria. O projeto não fixa documentos ou doações.
- **RN06.** Se o lote tiver duas unidades e forem solicitadas três, oferecer reduzir a quantidade ou revisar outra oferta. Nunca dividir silenciosamente entre preços. Uma reserva válida conserva seu preço até expirar. Com a devolução de vagas, um lote anterior ainda habilitado e dentro do prazo pode voltar a aparecer.
- **RN07.** Agrupar itens pela oferta. Congelar valor unitário, condição e taxa no fechamento. Total = soma de quantidade × valor unitário + taxa única. O preço do passe é próprio. Mudanças posteriores não alteram pedidos antigos.

### Capacidade e concorrência

- **RN08.** Saldo físico por setor e dia = capacidade − unidades pagas − reservas pendentes válidas que cobrem aquele dia. Saldo comercial por lote = limite − unidades pagas ou reservadas no lote. A venda possível é o menor entre o saldo do lote e os saldos físicos das datas cobertas.
- **RN09.** Somar a demanda de todos os itens por setor/dia e por lote antes de reservar. Bloquear os registros de capacidade e depois os lotes em ordem de id, reler saldos e gravar tudo na mesma transação. Se uma data falhar, desfazer a reserva inteira. Usar a mesma ordem nas alterações de capacidade e na confirmação. O carrinho não consome vagas.
- **RN10.** Exemplo com 8, 2 e 5 vagas livres e saldo comercial de 10 passes. Cabem 2 passes. Um passe mais duas diárias do segundo dia exige 3 vagas nesse dia e deve ser recusado. Dois passes aprovados deixam 6, 0 e 3 vagas. A venda de diárias no primeiro dia continua possível.

### Pedido, pagamento e acesso

- **RN11.** O visitante mantém o carrinho na sessão. A identificação é obrigatória para reservar. A chave de confirmação do comprador impede criar dois pedidos no duplo clique. Pedido pendente nasce com itens, prazo e histórico. Editar depois de reservar exige cancelar e revisar uma nova seleção.
- **RN12.** O simulador aceita aprovação, recusa ou ausência de resposta. Não coletar cartão ou enviar cobranças. Recusa mantém a reserva até o prazo. Cancelamento ou expiração libera saldo físico e comercial. Uma reserva vencida deixa de contar mesmo antes da rotina de expiração.
- **RN13.** Processar a resposta sob bloqueio do pedido, conferindo referência, valor e prazo. No instante do vencimento já é tarde. Ignorar respostas duplicadas e registrar retorno tardio sem emitir. Uma única aprovação efetiva por pedido. Pagamento, histórico e ingressos são gravados juntos.
- **RN14.** Emitir um código por unidade. O passe gera um código e até três entradas distintas. Validar pagamento, data, setor e benefício antes de registrar entrada. Falha de comprovação não consome o acesso. Não armazenar cópia do comprovante.
- **RN15.** Administrador não pode apagar itens vendidos, baixar limites abaixo do comprometido ou promover contas pelo formulário público. Pausar vendas preserva reservas válidas. Reembolso, transferência, gateway real e assentos numerados ficam fora desta versão.

## 4. Casos de uso e navegação

Mapa de casos de uso por ator. O comprador também pode executar as ações públicas. A identificação acontece somente ao reservar.

```mermaid
flowchart LR
 V[Visitante] --> A([Consultar agenda e mapa])
 V --> B([Montar carrinho])
 C[Comprador] --> B
 C --> D([Reservar pedido])
 D -. requer .-> E([Autenticar])
 C --> F([Simular pagamento])
 C --> G([Consultar ingressos])
 O[Administrador] --> H([Gerir agenda e vendas])
 O --> I([Consultar indicadores])
 O --> J([Validar entrada])
```

**UC01 · Comprar.** Pré-condição de edição publicada. Escolher palco, setor, duração, data quando diária, categoria e quantidade. Revisar lote e total, identificar-se e confirmar. Se preço ou disponibilidade mudar, retornar à revisão sem reservar. Se aprovado, abrir Meus ingressos. Se recusado, permitir nova tentativa enquanto houver prazo.

**UC02 · Publicar vendas.** Administrador configura dias, capacidades e produtos. Cadastra lotes e categorias, visualiza a oferta e publica. Se faltar capacidade cadastrada, preço ou condição obrigatória, manter rascunho e indicar o campo. Capacidade zero representa indisponibilidade.

**UC03 · Validar entrada.** Administrador escolhe setor e dia, consulta código e confere a condição. Registrar o acesso com operador e horário ou exibir motivo de recusa. Duas leituras simultâneas permitem uma entrada.

### Diagrama de atividades

```mermaid
flowchart TD
 A[Escolher setor] --> B{Duração}
 B -->|Diária| C[Selecionar data]
 B -->|Passe| D[Exibir três datas]
 C --> E[Escolher categoria e quantidade]
 D --> E
 E --> F[Revisar e entrar]
 F --> G{Oferta e saldo válidos?}
 G -->|Não| E
 G -->|Sim| H[Reservar]
 H --> I[Simular pagamento]
 I --> J{Resultado}
 J -->|Aprovado a tempo| K[Emitir ingressos]
 J -->|Recusado no prazo| I
 J -->|Expirado ou cancelado| L[Liberar vagas]
```

### Diagrama de sequência

```mermaid
sequenceDiagram
 actor C as Comprador
 participant S as Serviço de pedidos
 participant B as Banco
 participant P as Simulador
 C->>S: Confirmar seleção e chave
 S->>B: Bloquear saldos e validar demanda agregada
 alt Falta vaga ou mudou o preço
 B-->>S: Desfazer transação
 S-->>C: Solicitar revisão
 else Oferta válida
 S->>B: Gravar reserva e confirmar transação
 S-->>C: Mostrar total e prazo
 C->>S: Solicitar simulação
 S->>P: Enviar referência e total
 P-->>S: Responder tentativa
 S->>B: Bloquear pedido e conferir prazo
 alt Aprovação inédita no prazo
 S->>B: Pagar e emitir na mesma transação
 S-->>C: Disponibilizar códigos
 else Recusa, repetição ou atraso
 S->>B: Registrar resultado sem nova emissão
 S-->>C: Exibir estado atual
 end
 end
```

### Estados do pedido

```mermaid
stateDiagram-v2
 [*] --> Pendente
 Pendente --> Pendente : Recusa no prazo
 Pendente --> Pago : Aprovação válida
 Pendente --> Expirado : Fim do prazo
 Pendente --> Cancelado : Desistência
 Pago --> [*]
 Expirado --> [*]
 Cancelado --> [*]
```

## 5. Modelo conceitual e DER

O diagrama foi dividido pela responsabilidade das entidades. Edição, dia e oferta conectam os dois blocos. As cardinalidades permitem preparar o catálogo em rascunho. As regras de publicação restringem o conjunto final.

### Programação, estoque e preços

```mermaid
erDiagram
  EDICAO ||--o{ DIA : possui
  EDICAO ||--o{ PALCO : possui
  DIA ||--o{ APRESENTACAO : possui
  PALCO ||--o{ APRESENTACAO : possui
  ARTISTA ||--o{ APRESENTACAO : possui
  PALCO ||--o{ SETOR : possui
  SETOR ||--o{ CAPACIDADE : possui
  DIA ||--o{ CAPACIDADE : possui
  SETOR ||--o{ PRODUTO : possui
  PRODUTO ||--|{ COBERTURA : possui
  DIA ||--o{ COBERTURA : possui
  PRODUTO ||--o{ LOTE : possui
  LOTE ||--o{ OFERTA : possui
```

**Capacidade** liga setor e dia. **Cobertura** liga produto e dia. São relações diferentes. A primeira informa quantas pessoas cabem e a segunda determina quais saldos consultar. Uma oferta identifica categoria e preço em um lote específico.

### Conta, vendas e controle de entrada

```mermaid
erDiagram
  USUARIO ||--o{ RECUPERACAO : possui
  USUARIO ||--o{ PEDIDO : possui
  EDICAO ||--o{ PEDIDO : possui
  PEDIDO ||--|{ ITEM_PEDIDO : possui
  OFERTA ||--o{ ITEM_PEDIDO : possui
  PEDIDO ||--o{ PAGAMENTO : possui
  PEDIDO ||--|{ HISTORICO_PEDIDO : possui
  ITEM_PEDIDO ||--o{ INGRESSO : possui
  INGRESSO ||--o{ ENTRADA : possui
  DIA ||--o{ ENTRADA : possui
  USUARIO ||--o{ ENTRADA : valida
  USUARIO ||--o{ AUDITORIA : possui
```

O item vincula o pedido à oferta. Um item de quantidade dois gera dois ingressos após aprovação. Cada ingresso se relaciona com os dias efetivamente usados por meio de entrada. O usuário na entrada representa o operador.

### Diagrama de classes do domínio

```mermaid
classDiagram
 class Produto {
   +datasCobertas()
   +consultarDisponibilidade()
 }
 class Lote {
   +saldoComercial()
 }
 class Oferta {
   +precoVigente()
 }
 class Pedido {
   +calcularTotal()
   +reservar()
   +expirar()
   +cancelar()
 }
 class ItemPedido {
   +subtotal()
 }
 class Pagamento {
   +simular()
 }
 class Ingresso {
   +validarEntrada()
 }
 Produto "1" --> "*" Lote
 Lote "1" --> "*" Oferta
 Pedido "1" *-- "1..*" ItemPedido
 ItemPedido "*" --> "1" Oferta
 Pedido "1" --> "*" Pagamento
 ItemPedido "1" --> "*" Ingresso
```

## 6. Modelo relacional e dicionário

Proposta lógica para MySQL ou MariaDB com InnoDB e utf8mb4. Cada tabela possui id BIGINT UNSIGNED como PK. Cada campo listado em Chaves estrangeiras referencia o id da entidade homônima, com o mesmo tipo. UQ significa unicidade e ? indica campo opcional.

| Tabela | Chaves estrangeiras | Atributos e restrições |
|---|---|---|
| edicao | — | slug UQ, nome, local, cidade, uf, inicio, fim, taxa, status, historia? |
| dia | edicao_id | data_local, abertura, encerramento, UQ(edicao_id, data_local) |
| palco | edicao_id | nome, papel, mapa_url?, UQ(edicao_id, nome) |
| artista | — | slug UQ, nome_artistico, foto_url?, biografia? |
| apresentacao | dia_id, palco_id, artista_id | inicio, fim, destaque BOOL, ordem INT |
| setor | palco_id | codigo CHAR(2), nome, descricao, ativo BOOL, UQ(palco_id, codigo) |
| capacidade | setor_id, dia_id | limite INT, UQ(setor_id, dia_id) |
| produto | setor_id | duracao, status, rotulo, UQ(setor_id, rotulo) |
| cobertura | produto_id, dia_id | UQ(produto_id, dia_id) |
| lote | produto_id | numero INT, inicio, fim, limite INT, status, UQ(produto_id, numero) |
| oferta | lote_id | categoria, preco, condicao?, UQ(lote_id, categoria) |
| usuario | — | email UQ, nome, senha_hash, nascimento?, perfil, criado_em |
| recuperacao | usuario_id | token_hash UQ, expira_em, usado_em? |
| pedido | usuario_id, edicao_id | referencia UQ, chave_confirmacao, taxa_aplicada, status, criado_em, expira_em, UQ(usuario_id, chave_confirmacao) |
| item_pedido | pedido_id, oferta_id | quantidade INT, preco_unitario, condicao_aplicada?, UQ(pedido_id, oferta_id) |
| pagamento | pedido_id | referencia UQ, valor, resultado, criado_em, processado_em? |
| historico_pedido | pedido_id | status, registrado_em, motivo? |
| ingresso | item_pedido_id | codigo UQ, sequencia INT, emitido_em, UQ(item_pedido_id, sequencia) |
| entrada | ingresso_id, dia_id, usuario_id | registrado_em, UQ(ingresso_id, dia_id) |
| auditoria | usuario_id | entidade, registro_id, acao, antes_json?, depois_json?, motivo, registrado_em |

### Integridade e implementação futura

- Dinheiro em DECIMAL(10,2) não negativo. Quantidades e sequências positivas. Capacidades não negativas. Datas locais e nascimento em DATE. Instantes em DATETIME UTC com apresentação em America/Fortaleza. Textos curtos em VARCHAR, descrições longas em TEXT.
- Domínios controlados para perfil (comprador, administrador), duração (diária, passe), categoria (inteira, meia, social), pedido (pendente, pago, expirado, cancelado) e tentativa (iniciada, aprovada, recusada, tardia). Produto admite rascunho, publicado, pausado e encerrado. Lote pode ser habilitado ou desabilitado. Vigência e esgotamento são calculados.
- Usar FK com exclusão restrita para histórico. Verificar em transação que palco, dia, capacidade, cobertura e pedido pertencem à mesma edição. Exigir uma capacidade para cada par setor/dia coberto. Impedir dois produtos do mesmo setor com a mesma cobertura, mesmo com rótulos diferentes.
- Preço vigente vem da oferta. Ao alterar a inteira, recalcular a meia antes de publicar. Após uso, preservar vínculos, categoria e datas. A reserva é representada por pedido pendente e itens. Não manter um segundo contador de vagas sem reconciliação.
- Garantir uma aprovação por pedido com índice único sobre coluna gerada que recebe pedido_id apenas para resultado aprovado e NULL nos demais casos. Rejeitar sequências acima da quantidade. Entrada exige dia presente na cobertura. Auditoria registra o operador e a referência do objeto alterado sem senhas ou tokens.
- Índices de consulta em apresentacao(palco_id, inicio), apresentacao(artista_id, inicio), pedido(usuario_id, criado_em), pedido(status, expira_em), item_pedido(oferta_id, pedido_id), cobertura(dia_id, produto_id) e entrada(dia_id, registrado_em).
- Senhas e tokens de recuperação persistidos somente como hash. Aplicar autorização no servidor para cada recurso. Bloquear reutilização e vencimento do link de recuperação. Testar uso por teclado, foco visível, mensagens de erro associadas aos campos e seleção de setor sem depender de cores.

## 7. Relatórios e testes de aceitação

**Painel.** Somar quantidades de itens pagos para vendas, unidades cobertas por dia para ocupação comprometida e registros de entrada para presença. Mostrar reservas dentro do prazo em coluna própria. Somar os subtotais dos itens pagos e adicionar taxas uma vez por pedido. Em filtros por setor ou lote, mostrar receita dos itens sem ratear taxas. Separar dia da venda de dia de acesso. Nunca somar o preço integral de um passe três vezes ao cruzar a cobertura.

| Caso | Regra | Resultado verificável |
|---|---|---|
| T01 | RN01–03 | Trocar 04 do Oásis por Dunas limpa a seleção. Uma diária não aparece em outra data. |
| T02 | RN02 | Show que termina às 20h permite outro às 20h. Às 19h59, bloquear conflito de artista ou palco. |
| T03 | RN04–06 | Com uma unidade restante, solicitar duas não avança silenciosamente de lote. Após a última venda, mostrar o próximo lote habilitado e vigente. |
| T04 | RN05–07 | Em dados de ensaio com inteira de R$ 300, meia de R$ 150 e social de R$ 190, uma de cada soma R$ 658 com a taxa proposta. |
| T05 | RN08–10 | Reproduzir os saldos 8, 2 e 5. Recusar a combinação que exige três vagas no segundo dia sem reduzir os outros saldos. |
| T06 | RN09 | Dois compradores disputam uma vaga, um por passe e outro por diária. Só um pedido obtém a reserva. |
| T07 | RN11–13 | Duplo clique gera um pedido. Recusa permite repetir. Duas respostas de aprovação geram um único conjunto de códigos. |
| T08 | RN12–13 | Aprovação no instante da expiração não emite. Vagas e cota voltam a ficar disponíveis conforme a janela do lote. |
| T09 | RN14 | Um passe usado no primeiro dia recusa nova leitura nesse dia e admite a leitura no seguinte. Diária de outro dia é rejeitada. |
| T10 | RN14 | Sem comprovação exigida, recusar sem criar entrada. Após conferência válida, aceitar. |
| T11 | RN15 | Comprador não acessa painel ou pedido alheio. Administrador não reduz capacidade abaixo do comprometido. |
| T12 | RN07–10 | Um passe pago, usado duas vezes em dias distintos, representa uma venda, três vagas-dia e duas presenças. |
| T13 | RF19 | Link vencido ou reutilizado falha. Após sair, telas privadas exigem nova sessão. |

## 8. Impacto no protótipo

- **Ingressos** precisa de duração, data da diária, lote, categoria, quantidade e condição de acesso. Mostrar quais dias estão esgotados.
- **Carrinho** precisa de resumo por oferta, alteração de quantidade, aviso de troca de lote e retorno após login.
- **Compra** precisa de revisão, contagem da reserva, simulador, tela de recusa, expiração e confirmação.
- **Conta** precisa de pedidos, códigos e utilização por dia.
- **Administração** precisa de agenda, capacidade diária, editor de produtos e lotes, indicadores, consulta de pedidos e validação de entrada.

Esta etapa cobre especificação e modelagem. Os cenários são critérios para os testes futuros. Não foram executadas migrações ou vendas.
