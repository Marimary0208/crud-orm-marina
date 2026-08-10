import os
from flask import Flask, jsonify, request, render_template, redirect, url_for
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


    # =========================================================
    # 1. ROTAS DA API (Retornam JSON - cURL / Postman / Mobile)
    # =========================================================

    # API - Fornecedores
    @app.route('/fornecedores', methods=['POST'])
    def criar_fornecedor_api():
        dados = request.get_json()
        novo = Fornecedor(nome_empresa=dados['nome_empresa'], contato=dados['contato'])
        db.session.add(novo)
        db.session.commit()
        return jsonify(novo.to_dict()), 201

    @app.route('/fornecedores', methods=['GET'])
    def listar_fornecedores_api():
        fornecedores = Fornecedor.query.all()
        return jsonify([f.to_dict() for f in fornecedores])

    @app.route('/fornecedores/<int:id>', methods=['PUT'])
    def atualizar_fornecedor_api(id):
        fornecedor = Fornecedor.query.get_or_404(id)
        dados = request.get_json()
        if 'nome_empresa' in dados: fornecedor.nome_empresa = dados['nome_empresa']
        if 'contato' in dados: fornecedor.contato = dados['contato']
        db.session.commit()
        return jsonify(fornecedor.to_dict())

    @app.route('/fornecedores/<int:id>', methods=['DELETE'])
    def deletar_fornecedor_api(id):
        fornecedor = Fornecedor.query.get_or_404(id)
        db.session.delete(fornecedor)
        db.session.commit()
        return jsonify({"mensagem": "Fornecedor deletado com sucesso!"})

    # API - Produtos
    @app.route('/produtos', methods=['POST'])
    def criar_produto_api():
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
    def listar_produtos_api():
        produtos = Produto.query.all()
        return jsonify([p.to_dict() for p in produtos])

    @app.route('/produtos/<int:id>', methods=['PUT'])
    def atualizar_produto_api(id):
        produto = Produto.query.get_or_404(id)
        dados = request.get_json()
        if 'nome' in dados: produto.nome = dados['nome']
        if 'quantidade_estoque' in dados: produto.quantidade_estoque = dados['quantidade_estoque']
        if 'preco_custo' in dados: produto.preco_custo = dados['preco_custo']
        if 'preco_venda' in dados: produto.preco_venda = dados['preco_venda']
        if 'fornecedor_id' in dados: produto.fornecedor_id = dados['fornecedor_id']
        db.session.commit()
        return jsonify(produto.to_dict())

    @app.route('/produtos/<int:id>', methods=['DELETE'])
    def deletar_produto_api(id):
        produto = Produto.query.get_or_404(id)
        db.session.delete(produto)
        db.session.commit()
        return jsonify({"mensagem": "Produto deletado com sucesso!"})


    # =========================================================
    # 2. ROTAS DA INTERFACE WEB (Retornam HTML - Navegador)
    # =========================================================

    # Redireciona a página inicial do site para a tela de fornecedores
    @app.route('/')
    def index():
        return redirect('/web/fornecedores')

    # Tela de Fornecedores (Exibe a tabela e o formulário)
    @app.route('/web/fornecedores', methods=['GET', 'POST'])
    def web_fornecedores():
        if request.method == 'POST':
            novo = Fornecedor(
                nome_empresa=request.form['nome_empresa'],
                contato=request.form['contato']
            )
            db.session.add(novo)
            db.session.commit()
            return redirect('/web/fornecedores')

        fornecedores = Fornecedor.query.all()
        return render_template('fornecedores.html', fornecedores=fornecedores)

    # Excluir Fornecedor pelo botão da tabela HTML
    @app.route('/web/fornecedores/<int:id>/deletar', methods=['POST'])
    def web_deletar_fornecedor(id):
        fornecedor = Fornecedor.query.get_or_404(id)
        db.session.delete(fornecedor)
        db.session.commit()
        return redirect('/web/fornecedores')

    # Tela de Produtos (Exibe a tabela e o formulário)
    @app.route('/web/produtos', methods=['GET', 'POST'])
    def web_produtos():
        if request.method == 'POST':
            novo = Produto(
                nome=request.form['nome'],
                quantidade_estoque=int(request.form['quantidade_estoque']),
                preco_custo=float(request.form['preco_custo']),
                preco_venda=float(request.form['preco_venda']),
                fornecedor_id=int(request.form['fornecedor_id'])
            )
            db.session.add(novo)
            db.session.commit()
            return redirect('/web/produtos')

        produtos = Produto.query.all()
        fornecedores = Fornecedor.query.all()
        return render_template('produtos.html', produtos=produtos, fornecedores=fornecedores)

    # Excluir Produto pelo botão da tabela HTML
    @app.route('/web/produtos/<int:id>/deletar', methods=['POST'])
    def web_deletar_produto(id):
        produto = Produto.query.get_or_404(id)
        db.session.delete(produto)
        db.session.commit()
        return redirect('/web/produtos')

    return app