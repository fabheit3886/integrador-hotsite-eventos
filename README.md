# CajuFestival · Web

A branch feat/caju-web serve páginas HTML com Vue 3 no navegador, no formato do FloraWeb. A versão anterior em Flask continua na branch feat/caju-v2. Esta versão abre diretamente pelo index.html na raiz no Live Preview do VS Code. Mantenha a internet ativa para as bibliotecas do CDN.

## Como testar

1. Abra index.html pelo Live Preview. Escolha o palco Oásis e clique em Ver mapa.
2. Selecione o setor 04, escolha a diária de 13 de setembro e a meia. Confira o total de R$ 48 com a taxa.
3. Confirme a reserva e simule aprovação. Confira o código em Meu perfil.

Sem configuração, a faixa de demonstração indica que os pedidos ficam apenas no navegador. Não existe autenticação nessa modalidade. Dados locais não são migrados para a nuvem.

## Supabase exclusivo do CajuFestival

1. Use um projeto novo e vazio. Execute banco/caju.sql uma única vez no SQL Editor. O esquema inicial utiliza Auth, setores e pedidos com itens em JSONB e funções reservar e simular.
2. Ative o login por e-mail e configure a URL do site e o retorno para perfil.html no endereço do Live Preview ou da hospedagem.
3. Em assets/js/sessao.js informe apenas a URL e a chave publicável do CajuFestival. Nunca coloque a chave secreta ou service_role no navegador. Use localhost ou HTTPS.
4. Abra perfil.html e crie uma conta. Confirme o e-mail se solicitado. Ao entrar, retorne ao carrinho e confirme a reserva.
5. Teste com outra conta em uma janela privada. Os pedidos da primeira devem permanecer privados.

O carrinho fica no navegador. No modo conectado, a reserva recalcula preços e taxa, verifica cota e capacidade compartilhada por dia e expira após 15 minutos. A simulação de pagamento é acadêmica. Não há cobrança financeira. O catálogo visual em assets/js/dados-caju.js acompanha os valores iniciais do SQL. Mudanças de preço exigem atualizar ambos. O estoque é conferido ao reservar.

## Manutenção

- index.html, mapa.html, ingressos.html, carrinho.html e perfil.html são os pontos de entrada.
- assets/js/caju.js registra os componentes Vue e controla o fluxo.
- Tailwind 4 e daisyUI 5 são compilados junto com os estilos em sass/. Para alterar o visual, instale Node 22 ou 24, execute npm ci e npm run build na raiz. O arquivo assets/caju/app.css é gerado e versionado para o Live Preview. Não edite esse arquivo à mão.
- Para testar o banco isolado com PostgreSQL em memória, execute npm i --no-save --package-lock=false @electric-sql/pglite e node testes/banco.mjs. O teste simula auth.uid() e não usa credenciais reais.
- Os documentos em docs descrevem o modelo alvo. Este primeiro esquema tem um lote por setor e duração. Gestão, múltiplos lotes, recuperação de senha, edição de perfil e controle de entrada continuam pendentes. Arquivos legados do hotsite permanecem para referência.

## Projeto original

# integrador-hotsite-eventos
Grupo formado por:
Fábio Heitor Bezerra Pires
João Gabriel Fernandes Soares
Lucas Barbosa de Lima
Fábio Heitor Bezerra Pires,
João Gabriel Fernandes Soares,
Lucas Barbosa de Lima,
Állef Braz da Silva Santos

Representante: Fábio Heitor

Link Figma: https://www.figma.com/design/CYwE9Gmi7VeJGqB2boibiY/Projeto-Integrador-Hotsite-eventos?node-id=20184-1126&t=ZDzO1bq2EqHzz5l6-1
Link Github: https://github.com/fabheit3886/integrador-hotsite-eventos
Link Slide-Canva: https://www.canva.com/design/DAHA2JrebwA/fVzoDBItICFa6hDJOJdh9A/edit?utm_content=DAHA2JrebwA&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton
