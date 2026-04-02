"""
Aplicação Flask para Pomodoro Timer
Gerencia rotas HTTP e integração com lógica de negócio
"""

from flask import Flask, render_template, jsonify, request
from datetime import datetime
from pomodoro.core import PomodoroTimer
from storage.memory_repo import MemorySessionRepository

# Inicializar aplicação Flask
app = Flask(__name__)

# Configuração
app.config['JSON_SORT_KEYS'] = False
config = {
    'work': 25 * 60,
    'short_break': 5 * 60,
    'long_break': 15 * 60,
    'cycles_before_long': 4
}

# Instâncias globais (em produção, seriam gerenciadas por sessão de usuário)
timer = PomodoroTimer(config)
repository = MemorySessionRepository()


@app.route('/')
def index():
    """
    Rota principal que retorna a página HTML do timer
    """
    return render_template('index.html')


@app.route('/api/state', methods=['GET'])
def get_state():
    """
    Retorna o estado atual do timer e estatísticas do dia
    Response JSON com:
    - mode: modo atual (work, short_break, long_break)
    - remaining: segundos restantes
    - running: booleano se titulo está rodando
    - cycleCount: número de ciclos completados
    - sessionsCompleted: sessões completas hoje
    - focusedMinutes: minutos fokados hoje
    """
    today_stats = repository.get_today_stats()
    
    return jsonify({
        'mode': timer.state['mode'],
        'remaining': timer.state['remaining'],
        'running': timer.state['running'],
        'cycleCount': timer.state['cycleCount'],
        'sessionsCompleted': today_stats['sessions_completed'],
        'focusedMinutes': today_stats['focused_minutes']
    })


@app.route('/api/session', methods=['POST'])
def save_session():
    """
    Endpoint para salvar uma sessão Pomodoro completada
    Request JSON:
    - mode: modo da sessão (work, short_break, long_break)
    - duration: duração em segundos
    - completed: booleano indicando se foi completa
    """
    data = request.get_json()
    
    if not data or 'mode' not in data or 'duration' not in data:
        return jsonify({'error': 'Campos obrigatórios faltando'}), 400
    
    session_data = {
        'start': datetime.now().isoformat(),
        'end': datetime.now().isoformat(),
        'mode': data['mode'],
        'duration': data['duration'],
        'completed': data.get('completed', True)
    }
    
    repository.save_session(session_data)
    
    return jsonify({'success': True}), 201


@app.route('/api/history', methods=['GET'])
def get_history():
    """
    Retorna o histórico de sessões do dia
    """
    sessions = repository.get_today_sessions()
    return jsonify({'sessions': sessions})


@app.route('/api/settings', methods=['POST'])
def save_settings():
    """
    Endpoint para salvar configurações personalizadas
    Request JSON:
    - work: duração trabalho em segundos
    - short_break: duração pausa curta em segundos
    - long_break: duração pausa longa em segundos
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Dados vazios'}), 400
    
    # Atualizar configurações globais
    global config
    if 'work' in data:
        config['work'] = data['work']
    if 'short_break' in data:
        config['short_break'] = data['short_break']
    if 'long_break' in data:
        config['long_break'] = data['long_break']
    
    return jsonify({'success': True}), 200


# Tratamento de erros
@app.errorhandler(404)
def not_found(error):
    """Erro 404 - Não encontrado"""
    return jsonify({'error': 'Rota não encontrada'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Erro 500 - Erro interno do servidor"""
    return jsonify({'error': 'Erro interno do servidor'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
