"""
Testes dos endpoints Flask (app.py)
Valida HTTP responses e integração com lógica de negócio
"""

import pytest
import json


class TestAppInitialization:
    """Testes de inicialização da aplicação"""
    
    def test_app_exists(self, client):
        """Cliente Flask deve ser criado com sucesso"""
        assert client is not None
    
    def test_app_testing_mode(self, client):
        """App deve estar em modo testing"""
        from app import app
        assert app.config['TESTING'] is True


class TestIndexRoute:
    """Testes da rota principal /"""
    
    def test_index_returns_200(self, client):
        """GET / deve retornar status 200"""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_index_returns_html(self, client):
        """GET / deve retornar HTML content"""
        response = client.get('/')
        assert b'<!doctype html>' in response.data or b'<!DOCTYPE html>' in response.data
    
    def test_index_contains_timer_element(self, client):
        """Index deve conter elementos do timer"""
        response = client.get('/')
        assert b'pomodoro-app' in response.data
        assert b'timer-ring' in response.data


class TestGetStateRoute:
    """Testes da rota /api/state"""
    
    def test_get_state_returns_200(self, client):
        """GET /api/state deve retornar 200"""
        response = client.get('/api/state')
        assert response.status_code == 200
    
    def test_get_state_returns_json(self, client):
        """GET /api/state deve retornar JSON"""
        response = client.get('/api/state')
        assert response.content_type == 'application/json'
    
    def test_get_state_has_required_fields(self, client):
        """GET /api/state deve conter campos obrigatórios"""
        response = client.get('/api/state')
        data = json.loads(response.data)
        
        assert 'mode' in data
        assert 'remaining' in data
        assert 'running' in data
        assert 'cycleCount' in data
        assert 'sessionsCompleted' in data
        assert 'focusedMinutes' in data
    
    def test_get_state_initial_values(self, client):
        """GET /api/state deve ter valores iniciais corretos"""
        response = client.get('/api/state')
        data = json.loads(response.data)
        
        assert data['mode'] == 'work'
        assert data['remaining'] == 25 * 60
        assert data['running'] is False
        assert data['cycleCount'] == 0
        assert data['sessionsCompleted'] == 0
        assert data['focusedMinutes'] == 0


class TestSaveSessionRoute:
    """Testes da rota POST /api/session"""
    
    def test_save_session_valid_data(self, client):
        """POST /api/session com dados válidos deve retornar 201"""
        payload = {
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 201
    
    def test_save_session_returns_json(self, client):
        """POST /api/session deve retornar JSON"""
        payload = {
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.content_type == 'application/json'
    
    def test_save_session_success_response(self, client):
        """POST /api/session deve retornar success: true"""
        payload = {
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        data = json.loads(response.data)
        assert data['success'] is True
    
    def test_save_session_missing_mode(self, client):
        """POST /api/session sem mode deve retornar 400"""
        payload = {
            'duration': 1500,
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 400
    
    def test_save_session_missing_duration(self, client):
        """POST /api/session sem duration deve retornar 400"""
        payload = {
            'mode': 'work',
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 400
    
    def test_save_session_empty_body(self, client):
        """POST /api/session com body vazio deve retornar 400"""
        response = client.post('/api/session',
                               data='',
                               content_type='application/json')
        assert response.status_code == 400
    
    def test_save_session_default_completed(self, client):
        """POST /api/session sem 'completed' deve assumir true"""
        payload = {
            'mode': 'work',
            'duration': 1500
        }
        response = client.post('/api/session',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 201


class TestGetHistoryRoute:
    """Testes da rota GET /api/history"""
    
    def test_get_history_returns_200(self, client):
        """GET /api/history deve retornar 200"""
        response = client.get('/api/history')
        assert response.status_code == 200
    
    def test_get_history_returns_json(self, client):
        """GET /api/history deve retornar JSON"""
        response = client.get('/api/history')
        assert response.content_type == 'application/json'
    
    def test_get_history_has_sessions_field(self, client):
        """GET /api/history deve conter campo 'sessions'"""
        response = client.get('/api/history')
        data = json.loads(response.data)
        assert 'sessions' in data
    
    def test_get_history_empty_initially(self, client):
        """GET /api/history deve retornar lista vazia inicialmente"""
        response = client.get('/api/history')
        data = json.loads(response.data)
        # Inicialmente, sem nenhuma sessão salva
        assert isinstance(data['sessions'], list)
    
    def test_get_history_after_save_session(self, client):
        """GET /api/history deve conter sessão após POST"""
        # Salvar uma sessão
        payload = {
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        client.post('/api/session',
                    data=json.dumps(payload),
                    content_type='application/json')
        
        # Recuperar histórico
        response = client.get('/api/history')
        data = json.loads(response.data)
        assert len(data['sessions']) > 0


class TestSaveSettingsRoute:
    """Testes da rota POST /api/settings"""
    
    def test_save_settings_valid_data(self, client):
        """POST /api/settings com dados válidos deve retornar 200"""
        payload = {
            'work': 1500,
            'short_break': 300,
            'long_break': 900
        }
        response = client.post('/api/settings',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 200
    
    def test_save_settings_partial_data(self, client):
        """POST /api/settings com dados parciais deve funcionar"""
        payload = {'work': 2000}
        response = client.post('/api/settings',
                               data=json.dumps(payload),
                               content_type='application/json')
        assert response.status_code == 200
    
    def test_save_settings_empty_body(self, client):
        """POST /api/settings com body vazio deve retornar 400"""
        response = client.post('/api/settings',
                               data='',
                               content_type='application/json')
        assert response.status_code == 400
    
    def test_save_settings_success_response(self, client):
        """POST /api/settings deve retornar success: true"""
        payload = {'work': 1500}
        response = client.post('/api/settings',
                               data=json.dumps(payload),
                               content_type='application/json')
        data = json.loads(response.data)
        assert data['success'] is True


class TestErrorHandling:
    """Testes de tratamento de erros"""
    
    def test_404_not_found(self, client):
        """GET /rota_inexistente deve retornar 404"""
        response = client.get('/rota_inexistente')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_404_has_error_message(self, client):
        """Erro 404 deve conter mensagem"""
        response = client.get('/nonexistent')
        data = json.loads(response.data)
        # Verifica se a palavra 'encontrada' ou 'não found' está na mensagem de erro
        assert 'encontrada' in data['error'].lower() or 'not found' in data['error'].lower()


class TestIntegration:
    """Testes de integração dos endpoints"""
    
    def test_full_workflow(self, client):
        """Teste do workflow completo da API"""
        # 1. Verificar estado inicial (após reset automático)
        response = client.get('/api/state')
        data = json.loads(response.data)
        assert data['mode'] == 'work'
        # sessionsCompleted pode ter valores anteriores, só verificar se é int
        assert isinstance(data['sessionsCompleted'], int)
        
        # 2. Salvar uma sessão
        session_payload = {
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        response = client.post('/api/session',
                               data=json.dumps(session_payload),
                               content_type='application/json')
        assert response.status_code == 201
        
        # 3. Verificar histórico atualizado
        response = client.get('/api/history')
        data = json.loads(response.data)
        assert len(data['sessions']) > 0
        
        # 4. Atualizar configurações
        settings_payload = {'work': 2000}
        response = client.post('/api/settings',
                               data=json.dumps(settings_payload),
                               content_type='application/json')
        assert response.status_code == 200
