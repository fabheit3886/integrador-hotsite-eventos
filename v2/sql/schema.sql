-- CajuFestival | banco vazio
CREATE TABLE artista (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	slug VARCHAR(140) NOT NULL, 
	nome_artistico VARCHAR(140) NOT NULL, 
	foto_url VARCHAR(140) NOT NULL, 
	biografia TEXT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE edicao (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	slug VARCHAR(140) NOT NULL, 
	nome VARCHAR(140) NOT NULL, 
	local VARCHAR(140) NOT NULL, 
	cidade VARCHAR(140) NOT NULL, 
	uf VARCHAR(2) NOT NULL, 
	inicio DATETIME NOT NULL, 
	fim DATETIME NOT NULL, 
	taxa NUMERIC(10, 2) NOT NULL, 
	status VARCHAR(140) NOT NULL, 
	historia TEXT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug), 
	CHECK (fim > inicio), 
	CHECK (taxa >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE usuario (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	email VARCHAR(190) NOT NULL, 
	nome VARCHAR(140) NOT NULL, 
	senha_hash VARCHAR(255) NOT NULL, 
	perfil VARCHAR(140) NOT NULL, 
	criado_em DATETIME NOT NULL, 
	nascimento DATE, 
	PRIMARY KEY (id), 
	UNIQUE (email)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE auditoria (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	usuario_id INTEGER NOT NULL, 
	entidade VARCHAR(140) NOT NULL, 
	registro_id INTEGER NOT NULL, 
	acao VARCHAR(140) NOT NULL, 
	antes_json TEXT NOT NULL, 
	depois_json TEXT NOT NULL, 
	motivo VARCHAR(140) NOT NULL, 
	registrado_em DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuario (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE dia (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	edicao_id INTEGER NOT NULL, 
	data_local DATE NOT NULL, 
	abertura DATETIME NOT NULL, 
	encerramento DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (edicao_id, data_local), 
	CHECK (encerramento > abertura), 
	FOREIGN KEY(edicao_id) REFERENCES edicao (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE palco (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	edicao_id INTEGER NOT NULL, 
	nome VARCHAR(140) NOT NULL, 
	papel VARCHAR(140) NOT NULL, 
	mapa_url VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (edicao_id, nome), 
	FOREIGN KEY(edicao_id) REFERENCES edicao (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE pedido (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	usuario_id INTEGER NOT NULL, 
	edicao_id INTEGER NOT NULL, 
	referencia VARCHAR(140) NOT NULL, 
	chave_confirmacao VARCHAR(140) NOT NULL, 
	taxa_aplicada NUMERIC(10, 2) NOT NULL, 
	status VARCHAR(140) NOT NULL, 
	criado_em DATETIME NOT NULL, 
	expira_em DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (referencia), 
	UNIQUE (usuario_id, chave_confirmacao), 
	CHECK (taxa_aplicada >= 0), 
	FOREIGN KEY(usuario_id) REFERENCES usuario (id), 
	FOREIGN KEY(edicao_id) REFERENCES edicao (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE INDEX ix_pedido_status ON pedido (status, expira_em);

CREATE INDEX ix_pedido_usuario_id ON pedido (usuario_id, criado_em);

CREATE TABLE recuperacao (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	usuario_id INTEGER NOT NULL, 
	token_hash VARCHAR(140) NOT NULL, 
	expira_em DATETIME NOT NULL, 
	usado_em DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (token_hash), 
	FOREIGN KEY(usuario_id) REFERENCES usuario (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE apresentacao (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	dia_id INTEGER NOT NULL, 
	palco_id INTEGER NOT NULL, 
	artista_id INTEGER NOT NULL, 
	inicio DATETIME NOT NULL, 
	fim DATETIME NOT NULL, 
	destaque BOOL NOT NULL, 
	ordem INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (fim > inicio), 
	FOREIGN KEY(dia_id) REFERENCES dia (id), 
	FOREIGN KEY(palco_id) REFERENCES palco (id), 
	FOREIGN KEY(artista_id) REFERENCES artista (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE INDEX ix_apresentacao_artista_id ON apresentacao (artista_id, inicio);

CREATE INDEX ix_apresentacao_palco_id ON apresentacao (palco_id, inicio);

CREATE TABLE historico_pedido (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	pedido_id INTEGER NOT NULL, 
	status VARCHAR(140) NOT NULL, 
	registrado_em DATETIME NOT NULL, 
	motivo VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(pedido_id) REFERENCES pedido (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE pagamento (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	pedido_id INTEGER NOT NULL, 
	referencia VARCHAR(140) NOT NULL, 
	valor NUMERIC(10, 2) NOT NULL, 
	resultado VARCHAR(140) NOT NULL, 
	criado_em DATETIME NOT NULL, 
	processado_em DATETIME NOT NULL, 
	aprovado INTEGER GENERATED ALWAYS AS (CASE WHEN resultado = 'aprovado' THEN pedido_id ELSE NULL END), 
	PRIMARY KEY (id), 
	UNIQUE (referencia), 
	CHECK (valor >= 0), 
	FOREIGN KEY(pedido_id) REFERENCES pedido (id), 
	UNIQUE (aprovado)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE setor (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	palco_id INTEGER NOT NULL, 
	codigo VARCHAR(2) NOT NULL, 
	nome VARCHAR(140) NOT NULL, 
	descricao TEXT NOT NULL, 
	ativo BOOL NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (palco_id, codigo), 
	FOREIGN KEY(palco_id) REFERENCES palco (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE capacidade (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	setor_id INTEGER NOT NULL, 
	dia_id INTEGER NOT NULL, 
	limite INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (setor_id, dia_id), 
	CHECK (limite >= 0), 
	FOREIGN KEY(setor_id) REFERENCES setor (id), 
	FOREIGN KEY(dia_id) REFERENCES dia (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE produto (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	setor_id INTEGER NOT NULL, 
	duracao VARCHAR(140) NOT NULL, 
	status VARCHAR(140) NOT NULL, 
	rotulo VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (setor_id, rotulo), 
	FOREIGN KEY(setor_id) REFERENCES setor (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE cobertura (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	produto_id INTEGER NOT NULL, 
	dia_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (produto_id, dia_id), 
	FOREIGN KEY(produto_id) REFERENCES produto (id), 
	FOREIGN KEY(dia_id) REFERENCES dia (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE INDEX ix_cobertura_dia_id ON cobertura (dia_id, produto_id);

CREATE TABLE lote (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	produto_id INTEGER NOT NULL, 
	numero INTEGER NOT NULL, 
	inicio DATETIME NOT NULL, 
	fim DATETIME NOT NULL, 
	limite INTEGER NOT NULL, 
	status VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (produto_id, numero), 
	CHECK (fim > inicio), 
	CHECK (limite >= 0), 
	FOREIGN KEY(produto_id) REFERENCES produto (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE oferta (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	lote_id INTEGER NOT NULL, 
	categoria VARCHAR(140) NOT NULL, 
	preco NUMERIC(10, 2) NOT NULL, 
	condicao VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (lote_id, categoria), 
	CHECK (preco >= 0), 
	FOREIGN KEY(lote_id) REFERENCES lote (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE item_pedido (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	pedido_id INTEGER NOT NULL, 
	oferta_id INTEGER NOT NULL, 
	quantidade INTEGER NOT NULL, 
	preco_unitario NUMERIC(10, 2) NOT NULL, 
	condicao_aplicada VARCHAR(140) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (pedido_id, oferta_id), 
	CHECK (quantidade > 0), 
	CHECK (preco_unitario >= 0), 
	FOREIGN KEY(pedido_id) REFERENCES pedido (id), 
	FOREIGN KEY(oferta_id) REFERENCES oferta (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE INDEX ix_item_pedido_oferta_id ON item_pedido (oferta_id, pedido_id);

CREATE TABLE ingresso (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	item_pedido_id INTEGER NOT NULL, 
	codigo VARCHAR(140) NOT NULL, 
	sequencia INTEGER NOT NULL, 
	emitido_em DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (codigo), 
	UNIQUE (item_pedido_id, sequencia), 
	CHECK (sequencia > 0), 
	FOREIGN KEY(item_pedido_id) REFERENCES item_pedido (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE TABLE entrada (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	ingresso_id INTEGER NOT NULL, 
	dia_id INTEGER NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	registrado_em DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (ingresso_id, dia_id), 
	FOREIGN KEY(ingresso_id) REFERENCES ingresso (id), 
	FOREIGN KEY(dia_id) REFERENCES dia (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuario (id)
)ENGINE=InnoDB CHARSET=utf8mb4;

CREATE INDEX ix_entrada_dia_id ON entrada (dia_id, registrado_em);
