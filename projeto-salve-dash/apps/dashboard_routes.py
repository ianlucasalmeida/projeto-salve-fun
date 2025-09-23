# /backend/apps/dashboard_routes.py
from flask import Blueprint, jsonify
from app.utils.auth import token_required

dashboard_bp = Blueprint('dashboard_bp', __name__)

@dashboard_bp.route('/models', methods=['GET'])
@token_required
def get_trained_models(current_user):
    # Em um caso real, buscaríamos isso do banco de dados (tabela performance_modelos)
    # Por agora, vamos retornar dados de exemplo
    if current_user['role'] != 'gestor':
        return jsonify({'message': 'Acesso não autorizado!'}), 403

    mock_models = [
        {'id': 1, 'trained_at': '2025-09-22', 'f1_score': 0.85, 'status': 'Ativo'},
        {'id': 2, 'trained_at': '2025-08-15', 'f1_score': 0.82, 'status': 'Pausado'},
    ]
    return jsonify(mock_models)