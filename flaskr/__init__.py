import os
from flask import Flask, jsonify, request
from flaskr.db import db, Fornecedor, Produto

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    # Configurações do SQLAlchemy (ORM)
    app.config.from_mapping(
        SECRET_KEY='dev',
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(app.instance_path, 'estoque.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)

    # Garante que a pasta instance existe
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Inicializa o ORM com a aplicação Flask
    db.init_app(app)

    # Cria as tabelas do banco de dados automaticamente
    with app.app_context():
        db.create_all()

    # --- ROTAS DO FORNECEDOR ---
    @app.route('/fornecedores', methods=['POST'])
    def criar_fornecedor():
        dados = request.get_json()
        novo = Fornecedor(
            nome_empresa=dados['nome_empresa'],
            contato=dados['contato']
        )
        db.session.add(novo)
        db.session.commit()
        return jsonify(novo.to_dict()), 201

    @app.route('/fornecedores', methods=['GET'])
    def listar_fornecedores():
        fornecedores = Fornecedor.query.all()
        return jsonify([f.to_dict() for f in fornecedores])

    @app.route('/fornecedores/<int:id>', methods=['PUT'])
    def atualizar_fornecedor(id):
        fornecedor = Fornecedor.query.get_or_404(id)
        dados = request.get_json()

        if 'nome_empresa' in dados:
            fornecedor.nome_empresa = dados['nome_empresa']
        if 'contato' in dados:
            fornecedor.contato = dados['contato']

        db.session.commit()
        return jsonify(fornecedor.to_dict())

    @app.route('/fornecedores/<int:id>', methods=['DELETE'])
    def deletar_fornecedor(id):
        fornecedor = Fornecedor.query.get_or_404(id)
        db.session.delete(fornecedor)
        db.session.commit()
        return jsonify({"mensagem": "Fornecedor deletado com sucesso!"})

    # --- ROTAS DO PRODUTO ---
    @app.route('/produtos', methods=['POST'])
    def criar_produto():
        dados = request.get_json()
        novo = Produto(
            nome=dados['nome'],
            quantidade_estoque=dados.get('quantidade_estoque', 0),
            preco_custo=dados['preco_custo'],
            preco_venda=dados['preco_venda'],
            fornecedor_id=dados['fornecedor_id']
        )
        db.session.add(novo)
        db.session.commit()
        return jsonify(novo.to_dict()), 201

    @app.route('/produtos', methods=['GET'])
    def listar_produtos():
        produtos = Produto.query.all()
        return jsonify([p.to_dict() for p in produtos])

    @app.route('/produtos/<int:id>', methods=['PUT'])
    def atualizar_produto(id):
        produto = Produto.query.get_or_404(id)
        dados = request.get_json()

        if 'nome' in dados:
            produto.nome = dados['nome']
        if 'quantidade_estoque' in dados:
            produto.quantidade_estoque = dados['quantidade_estoque']
        if 'preco_custo' in dados:
            produto.preco_custo = dados['preco_custo']
        if 'preco_venda' in dados:
            produto.preco_venda = dados['preco_venda']
        if 'fornecedor_id' in dados:
            produto.fornecedor_id = dados['fornecedor_id']

        db.session.commit()
        return jsonify(produto.to_dict())

    @app.route('/produtos/<int:id>', methods=['DELETE'])
    def deletar_produto(id):
        produto = Produto.query.get_or_404(id)
        db.session.delete(produto)
        db.session.commit()
        return jsonify({"mensagem": "Produto deletado com sucesso!"})

    return app