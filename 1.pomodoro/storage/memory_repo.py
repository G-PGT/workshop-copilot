"""
Interface abstrata e implementação em memória do repositório de sessões
Responsável por persistência e consulta de dados
"""

from datetime import datetime
from abc import ABC, abstractmethod


class SessionRepository(ABC):
    """Interface abstrata para repositório de sessões"""
    
    @abstractmethod
    def save_session(self, session_data):
        """Salva uma sessão"""
        pass
    
    @abstractmethod
    def get_today_sessions(self):
        """Retorna todas as sessões de hoje"""
        pass
    
    @abstractmethod
    def get_today_stats(self):
        """Retorna estatísticas do dia"""
        pass
    
    @abstractmethod
    def get_history(self, days=7):
        """Retorna histórico de X dias"""
        pass


class MemorySessionRepository(SessionRepository):
    """
    Implementação em memória do repositório (para testes e desenvolvimento)
    Armazena dados em estrutura de dados Python em memória
    """
    
    def __init__(self):
        """Inicializa repositório vazio"""
        self.sessions = []
    
    def save_session(self, session_data):
        """
        Salva uma sessão em memória
        
        Args:
            session_data (dict): Dados da sessão
        """
        self.sessions.append(session_data)
    
    def get_today_sessions(self):
        """
        Retorna todas as sessões de hoje
        
        Returns:
            list: Lista de sessões de hoje
        """
        today = datetime.now().date()
        today_sessions = []
        
        for session in self.sessions:
            session_date = datetime.fromisoformat(session['start']).date()
            if session_date == today:
                today_sessions.append(session)
        
        return today_sessions
    
    def get_today_stats(self):
        """
        Calcula estatísticas do dia
        
        Returns:
            dict: Dicionário com 'sessions_completed' e 'focused_minutes'
        """
        today_sessions = self.get_today_sessions()
        
        sessions_completed = sum(1 for s in today_sessions if s.get('completed', False))
        focused_minutes = sum(s['duration'] // 60 for s in today_sessions if s['mode'] == 'work')
        
        return {
            'sessions_completed': sessions_completed,
            'focused_minutes': focused_minutes
        }
    
    def get_history(self, days=7):
        """
        Retorna histórico de últimas N sessões
        
        Args:
            days (int): Número de sessões a retornar
            
        Returns:
            list: Lista de sessões recentes
        """
        return self.sessions[-days:] if self.sessions else []
