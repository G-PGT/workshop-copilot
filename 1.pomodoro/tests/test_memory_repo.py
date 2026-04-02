"""
Testes unitários para MemorySessionRepository (storage/memory_repo.py)
Testa persistência e consulta de dados em memória
"""

import pytest
from datetime import datetime, timedelta
from storage.memory_repo import MemorySessionRepository


class TestMemoryRepositoryInitialization:
    """Testes de inicialização do repositório"""
    
    def test_repository_initializes_empty(self, new_repository):
        """Repositório deve inicializar vazio"""
        assert len(new_repository.sessions) == 0


class TestMemoryRepositorySaveSession:
    """Testes de salvamento de sessão"""
    
    def test_save_session_adds_data(self, new_repository):
        """Salvar sessão deve adicionar à lista"""
        session_data = {
            'start': datetime.now().isoformat(),
            'end': datetime.now().isoformat(),
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        new_repository.save_session(session_data)
        assert len(new_repository.sessions) == 1
        assert new_repository.sessions[0] == session_data
    
    def test_save_multiple_sessions(self, new_repository):
        """Deve salvar múltiplas sessões"""
        for i in range(5):
            session_data = {
                'start': datetime.now().isoformat(),
                'end': datetime.now().isoformat(),
                'mode': 'work',
                'duration': 1500 + i * 100,
                'completed': True
            }
            new_repository.save_session(session_data)
        
        assert len(new_repository.sessions) == 5


class TestMemoryRepositoryGetTodaySessions:
    """Testes de recuperação de sessões do dia"""
    
    def test_get_today_sessions_empty(self, new_repository):
        """Deve retornar lista vazia se não houver sessões"""
        sessions = new_repository.get_today_sessions()
        assert sessions == []
    
    def test_get_today_sessions_filters_correctly(self, new_repository):
        """Deve retornar apenas sessões de hoje"""
        today = datetime.now()
        yesterday = today - timedelta(days=1)
        
        # Adicionar sessão de hoje
        today_session = {
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        new_repository.save_session(today_session)
        
        # Adicionar sessão de ontem
        yesterday_session = {
            'start': yesterday.isoformat(),
            'end': yesterday.isoformat(),
            'mode': 'work',
            'duration': 1500,
            'completed': True
        }
        new_repository.save_session(yesterday_session)
        
        today_sessions = new_repository.get_today_sessions()
        assert len(today_sessions) == 1
        assert today_sessions[0] == today_session
    
    def test_get_today_sessions_multiple(self, new_repository):
        """Deve retornar múltiplas sessões de hoje"""
        today = datetime.now()
        
        for i in range(3):
            session = {
                'start': today.isoformat(),
                'end': today.isoformat(),
                'mode': 'work',
                'duration': 1500,
                'completed': True
            }
            new_repository.save_session(session)
        
        today_sessions = new_repository.get_today_sessions()
        assert len(today_sessions) == 3


class TestMemoryRepositoryGetTodayStats:
    """Testes de cálculo de estatísticas do dia"""
    
    def test_get_today_stats_empty(self, new_repository):
        """Stats vazio deve retornar zeros"""
        stats = new_repository.get_today_stats()
        assert stats['sessions_completed'] == 0
        assert stats['focused_minutes'] == 0
    
    def test_get_today_stats_counts_completed(self, new_repository):
        """Deve contar apenas sessões completas"""
        today = datetime.now()
        
        # Sessão completa
        new_repository.save_session({
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'work',
            'duration': 1500,
            'completed': True
        })
        
        # Sessão incompleta
        new_repository.save_session({
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'work',
            'duration': 1500,
            'completed': False
        })
        
        stats = new_repository.get_today_stats()
        assert stats['sessions_completed'] == 1
    
    def test_get_today_stats_calculates_focused_minutes(self, new_repository):
        """Deve calcular minutos de foco apenas de sessões work"""
        today = datetime.now()
        
        # 25 minutos de work
        new_repository.save_session({
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'work',
            'duration': 25 * 60,
            'completed': True
        })
        
        # 5 minutos de pausa (não conta)
        new_repository.save_session({
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'short_break',
            'duration': 5 * 60,
            'completed': True
        })
        
        stats = new_repository.get_today_stats()
        assert stats['focused_minutes'] == 25
    
    def test_get_today_stats_multiple_work_sessions(self, new_repository):
        """Deve somar múltiplas sessões de trabalho"""
        today = datetime.now()
        
        for i in range(4):
            new_repository.save_session({
                'start': today.isoformat(),
                'end': today.isoformat(),
                'mode': 'work',
                'duration': 25 * 60,
                'completed': True
            })
        
        stats = new_repository.get_today_stats()
        assert stats['sessions_completed'] == 4
        assert stats['focused_minutes'] == 100
    
    def test_get_today_stats_ignores_previous_days(self, new_repository):
        """Stats deve ignorar sessões de dias anteriores"""
        today = datetime.now()
        yesterday = today - timedelta(days=1)
        
        # Sessão de ontem
        new_repository.save_session({
            'start': yesterday.isoformat(),
            'end': yesterday.isoformat(),
            'mode': 'work',
            'duration': 25 * 60,
            'completed': True
        })
        
        # Sessão de hoje
        new_repository.save_session({
            'start': today.isoformat(),
            'end': today.isoformat(),
            'mode': 'work',
            'duration': 25 * 60,
            'completed': True
        })
        
        stats = new_repository.get_today_stats()
        assert stats['sessions_completed'] == 1
        assert stats['focused_minutes'] == 25


class TestMemoryRepositoryGetHistory:
    """Testes de recuperação de histórico"""
    
    def test_get_history_empty(self, new_repository):
        """Histórico vazio deve retornar lista vazia"""
        history = new_repository.get_history()
        assert history == []
    
    def test_get_history_default_7_days(self, new_repository):
        """Default deve retornar últimas 7 sessões"""
        for i in range(10):
            new_repository.save_session({
                'start': datetime.now().isoformat(),
                'end': datetime.now().isoformat(),
                'mode': 'work',
                'duration': 1500,
                'completed': True
            })
        
        history = new_repository.get_history()
        assert len(history) == 7
    
    def test_get_history_custom_days(self, new_repository):
        """Deve respeitar parâmetro customizado de dias"""
        for i in range(20):
            new_repository.save_session({
                'start': datetime.now().isoformat(),
                'end': datetime.now().isoformat(),
                'mode': 'work',
                'duration': 1500,
                'completed': True
            })
        
        history = new_repository.get_history(days=5)
        assert len(history) == 5


class TestMemoryRepositoryIntegration:
    """Testes de integração do repositório"""
    
    def test_full_workflow(self, new_repository):
        """Teste do workflow completo do repositório"""
        today = datetime.now()
        
        # Criar 4 ciclos Pomodoro
        for i in range(4):
            # Trabalho
            new_repository.save_session({
                'start': today.isoformat(),
                'end': today.isoformat(),
                'mode': 'work',
                'duration': 25 * 60,
                'completed': True
            })
            
            # Pausa
            mode = 'long_break' if (i + 1) % 4 == 0 else 'short_break'
            duration = 15 * 60 if mode == 'long_break' else 5 * 60
            
            new_repository.save_session({
                'start': today.isoformat(),
                'end': today.isoformat(),
                'mode': mode,
                'duration': duration,
                'completed': True
            })
        
        # Validar estatísticas
        stats = new_repository.get_today_stats()
        assert stats['sessions_completed'] == 8
        assert stats['focused_minutes'] == 100
        
        # Validar histórico
        history = new_repository.get_history(days=100)
        assert len(history) == 8
