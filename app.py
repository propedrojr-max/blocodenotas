from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///notas.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'sua_chave_secreta_aqui'

db = SQLAlchemy(app)

class Nota(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'conteudo': self.conteudo,
            'data_criacao': self.data_criacao.strftime('%d/%m/%Y %H:%M'),
            'data_atualizacao': self.data_atualizacao.strftime('%d/%m/%Y %H:%M')
        }

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

# API para gerenciar notas
@app.route('/api/notas', methods=['GET', 'POST'])
def gerenciar_notas():
    if request.method == 'GET':
        search = request.args.get('search', '')
        if search:
            notas = Nota.query.filter(
                Nota.titulo.contains(search) | Nota.conteudo.contains(search)
            ).order_by(Nota.data_atualizacao.desc()).all()
        else:
            notas = Nota.query.order_by(Nota.data_atualizacao.desc()).all()
        
        return jsonify([nota.to_dict() for nota in notas])
    
    elif request.method == 'POST':
        data = request.get_json()
        nova_nota = Nota(
            titulo=data['titulo'],
            conteudo=data['conteudo']
        )
        db.session.add(nova_nota)
        db.session.commit()
        return jsonify(nova_nota.to_dict())

@app.route('/api/notas/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def gerenciar_nota(id):
    nota = Nota.query.get_or_404(id)
    
    if request.method == 'GET':
        return jsonify(nota.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        nota.titulo = data['titulo']
        nota.conteudo = data['conteudo']
        nota.data_atualizacao = datetime.utcnow()
        db.session.commit()
        return jsonify(nota.to_dict())
    
    elif request.method == 'DELETE':
        db.session.delete(nota)
        db.session.commit()
        return jsonify({'message': 'Nota excluída com sucesso'})

if __name__ == '__main__':
    app.run(debug=True)