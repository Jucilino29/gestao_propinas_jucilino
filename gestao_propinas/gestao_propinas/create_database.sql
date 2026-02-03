
-- CRIAR BANCO DE DADOS BÁSICO
CREATE DATABASE IF NOT EXISTS gestao_propinas 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE gestao_propinas;

-- TABELA USERS
CREATE TABLE IF NOT EXISTS users (
    id CHAR(36) NOT NULL PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    nome VARCHAR(150) NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    tipo VARCHAR(20) NOT NULL DEFAULT 'funcionario',
    ativo BOOLEAN DEFAULT TRUE,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- INSERIR ADMIN
INSERT INTO users (id, username, email, nome, password_hash, tipo) 
VALUES (
    UUID(),
    'admin', 
    'admin@escola.com', 
    'Administrador',
    '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW',
    'admin'
);

SELECT '✅ Banco de dados criado com sucesso!' as mensagem;
