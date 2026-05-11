-- ============================================================
-- BANCO DE DADOS: gerenciador_financeiro_profissional
-- ============================================================

DROP DATABASE IF EXISTS gerenciador_financeiro_profissional;
CREATE DATABASE gerenciador_financeiro_profissional
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE gerenciador_financeiro_profissional;

-- ============================================================
-- TABELA: usuarios
-- Cada registro representa um usuário do sistema.
-- Todo dado financeiro deve sempre estar vinculado a um usuario_id.
-- ============================================================

CREATE TABLE usuarios (
    id CHAR(36) PRIMARY KEY, -- UUID padrão
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL, -- nunca armazenar senha em texto puro
    foto_perfil TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: categorias
-- Categorias são GLOBAIS.
-- Não pertencem a um usuário específico.
-- A natureza define se é RECEITA ou DESPESA.
-- Transações não possuem tipo próprio. A natureza vem da categoria.
-- ============================================================

CREATE TABLE categorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    natureza ENUM('receita','despesa') NOT NULL,
    ativo BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: contas
-- Cada conta pertence obrigatoriamente a um usuário.
-- Saldo NÃO é armazenado.
-- O saldo deve ser calculado pela soma das transações.
-- ============================================================

CREATE TABLE contas (
    id CHAR(36) PRIMARY KEY,
    usuario_id CHAR(36) NOT NULL,
    nome VARCHAR(100) NOT NULL,
    tipo ENUM('corrente','poupanca','carteira','investimento') NOT NULL,
    moeda VARCHAR(10) DEFAULT 'BRL',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_contas_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: grupos_transferencia
-- Representa uma transferência entre duas contas.
-- Uma transferência sempre gera DUAS transações:
-- 1 despesa (origem)
-- 1 receita (destino)
-- Ambas compartilham o mesmo grupo_transferencia_id.
-- ============================================================

CREATE TABLE grupos_transferencia (
    id CHAR(36) PRIMARY KEY,
    usuario_id CHAR(36) NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_grupo_transferencia_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: transacoes
-- Tabela central do sistema.
-- Registra receitas e despesas.
-- O tipo da transação NÃO existe aqui.
-- A natureza é determinada pela categoria.
-- valor sempre deve ser positivo.
-- ============================================================

CREATE TABLE transacoes (
    id CHAR(36) PRIMARY KEY,
    usuario_id CHAR(36) NOT NULL,
    conta_id CHAR(36) NOT NULL,
    categoria_id INT NOT NULL,
    grupo_transferencia_id CHAR(36) NULL,
    valor DECIMAL(15,2) NOT NULL CHECK (valor > 0),
    descricao TEXT,
    data_transacao DATE NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_transacoes_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_transacoes_conta
        FOREIGN KEY (conta_id)
        REFERENCES contas(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_transacoes_categoria
        FOREIGN KEY (categoria_id)
        REFERENCES categorias(id),

    CONSTRAINT fk_transacoes_grupo_transferencia
        FOREIGN KEY (grupo_transferencia_id)
        REFERENCES grupos_transferencia(id)
        ON DELETE SET NULL
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: contas_investimento
-- Cada conta de investimento pertence a um usuário.
-- ============================================================

CREATE TABLE contas_investimento (
    id CHAR(36) PRIMARY KEY,
    usuario_id CHAR(36) NOT NULL,
    nome VARCHAR(100) NOT NULL,
    corretora VARCHAR(100),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_contas_investimento_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: ativos
-- Ativos financeiros dentro de uma conta de investimento.
-- ============================================================

CREATE TABLE ativos (
    id CHAR(36) PRIMARY KEY,
    conta_investimento_id CHAR(36) NOT NULL,
    simbolo VARCHAR(20) NOT NULL,
    nome VARCHAR(100),
    tipo ENUM('acao','fii','cripto','renda_fixa','outro'),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_ativos_conta_investimento
        FOREIGN KEY (conta_investimento_id)
        REFERENCES contas_investimento(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



-- ============================================================
-- TABELA: movimentacoes_ativo
-- Registra compra e venda de ativos.
-- quantidade e preco_unitario sempre positivos.
-- ============================================================

CREATE TABLE movimentacoes_ativo (
    id CHAR(36) PRIMARY KEY,
    ativo_id CHAR(36) NOT NULL,
    operacao ENUM('compra','venda') NOT NULL,
    quantidade DECIMAL(15,4) NOT NULL CHECK (quantidade > 0),
    preco_unitario DECIMAL(15,2) NOT NULL CHECK (preco_unitario > 0),
    data_operacao DATE NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_movimentacoes_ativo
        FOREIGN KEY (ativo_id)
        REFERENCES ativos(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;



-- ============================================================
-- INSERÇÃO DE CATEGORIAS PADRÃO (GLOBAIS)
-- Essas categorias podem ser usadas por qualquer usuário.
-- ============================================================

INSERT INTO categorias (nome, natureza) VALUES
('Salário', 'receita'),
('Freelance', 'receita'),
('Dividendos', 'receita'),
('Investimentos', 'receita'),
('Venda de Ativos', 'receita'),
('Outras Receitas', 'receita'),

('Alimentação', 'despesa'),
('Moradia', 'despesa'),
('Aluguel', 'despesa'),
('Água', 'despesa'),
('Luz', 'despesa'),
('Internet', 'despesa'),
('Transporte', 'despesa'),
('Combustível', 'despesa'),
('Educação', 'despesa'),
('Saúde', 'despesa'),
('Lazer', 'despesa'),
('Cartão de Crédito', 'despesa'),
('Impostos', 'despesa'),
('Assinaturas', 'despesa'),
('Manutenção', 'despesa'),
('Outras Despesas', 'despesa');

-- ============================================================
-- FIM DO SCRIPT
-- ============================================================