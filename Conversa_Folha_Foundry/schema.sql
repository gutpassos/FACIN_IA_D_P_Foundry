CREATE TABLE tb_servidores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf_mascarado TEXT NOT NULL,
    matricula_hash TEXT NOT NULL UNIQUE,
    orgao TEXT NOT NULL,
    cargo TEXT NOT NULL
);

CREATE TABLE tb_folha_pagamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matricula_hash TEXT NOT NULL,
    competencia INTEGER NOT NULL,
    vencimentos REAL NOT NULL,
    descontos REAL NOT NULL,
    liquido REAL NOT NULL,
    FOREIGN KEY (matricula_hash) REFERENCES tb_servidores(matricula_hash)
);