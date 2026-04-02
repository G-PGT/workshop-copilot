"""
Configuração compartilhada de fixtures para testes pytest
"""

import pytest
from app import app as flask_app, timer, repository


@pytest.fixture
def config():
    """Fixture com configuração padrão do timer"""
    return {
        'work': 25 * 60,
        'short_break': 5 * 60,
        'long_break': 15 * 60,
        'cycles_before_long': 4
    }


@pytest.fixture(autouse=True)
def reset_app_state():
    """Fixture que reseta o estado global antes de cada teste"""
    # Resetar repositório
    repository.sessions.clear()
    # Resetar timer
    timer.reset()
    yield
    # Cleanup após teste
    repository.sessions.clear()
    timer.reset()


@pytest.fixture
def new_timer(config):
    """Fixture com nova instância do timer (sem estado global)"""
    from pomodoro.core import PomodoroTimer
    return PomodoroTimer(config)


@pytest.fixture
def new_repository():
    """Fixture com novo repositório em memória (sem estado global)"""
    from storage.memory_repo import MemorySessionRepository
    return MemorySessionRepository()


@pytest.fixture
def client():
    """Fixture do cliente Flask para testes de API"""
    flask_app.config['TESTING'] = True
    
    with flask_app.test_client() as client:
        yield client
