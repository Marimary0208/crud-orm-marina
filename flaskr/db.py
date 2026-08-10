from flask_sqlalchemy import SQLAlchemy

# Instância do ORM
db = SQLAlchemy()

# Modelo 1: Tabela Fornecedor
class Fornecedor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_empresa = db.Column(db.String(100), nullable=False)
    contato = db.Column(db.String(100), nullable=False)
    
    # Relacionamento com produtos
    produtos = db.relationship('Produto', backref='fornecedor', lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "nome_empresa": self.nome_empresa,
            "contato": self.contato
        }

# Modelo 2: Tabela Produto
class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    quantidade_estoque = db.Column(db.Integer, nullable=False, default=0)
    preco_custo = db.Column(db.Float, nullable=False)
    preco_venda = db.Column(db.Float, nullable=False)
    fornecedor_id = db.Column(db.Integer, db.ForeignKey('fornecedor.id'), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "quantidade_estoque": self.quantidade_estoque,
            "preco_custo": self.preco_custo,
            "preco_venda": self.preco_venda,
            "fornecedor_id": self.fornecedor_id
        }