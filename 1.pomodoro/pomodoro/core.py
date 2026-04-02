"""
Lógica de negócio do Pomodoro Timer
Gerencia estados, transições e duração das sessões
"""


class PomodoroTimer:
    """
    Classe principal que gerencia o estado do timer Pomodoro
    Responsável por transições de estado e cálculos de tempo
    """
    
    def __init__(self, config):
        """
        Inicializa o timer com configuração
        
        Args:
            config (dict): Dicionário com durações:
                - work: segundos para trabalho
                - short_break: segundos para pausa curta
                - long_break: segundos para pausa longa
                - cycles_before_long: ciclos antes de pausa longa
        """
        self.config = config
        self.state = {
            'mode': 'work',
            'remaining': config['work'],
            'running': False,
            'cycleCount': 0
        }
    
    def get_current_duration(self):
        """
        Retorna a duração total do modo atual
        
        Returns:
            int: Duração em segundos
        """
        if self.state['mode'] == 'work':
            return self.config['work']
        elif self.state['mode'] == 'short_break':
            return self.config['short_break']
        elif self.state['mode'] == 'long_break':
            return self.config['long_break']
        return self.config['work']
    
    def tick(self, delta_seconds):
        """
        Avança o timer em delta_seconds
        
        Args:
            delta_seconds (int): Segundos para avançar
            
        Returns:
            bool: True se ciclo foi completado, False caso contrário
        """
        if not self.state['running']:
            return False
        
        self.state['remaining'] -= delta_seconds
        
        if self.state['remaining'] <= 0:
            self.state['remaining'] = 0
            return True  # Ciclo completado
        
        return False
    
    def complete_cycle(self):
        """
        Completa o ciclo atual e transiciona para próximo modo
        
        Returns:
            str: Novo modo ('work', 'short_break', 'long_break')
        """
        if self.state['mode'] == 'work':
            # Trabalho terminado, contar como ciclo
            self.state['cycleCount'] += 1
            
            # Determinar próximo modo
            if self.state['cycleCount'] % self.config['cycles_before_long'] == 0:
                self.state['mode'] = 'long_break'
            else:
                self.state['mode'] = 'short_break'
        else:
            # Pausa terminada, voltar ao trabalho
            self.state['mode'] = 'work'
        
        # Resetar tempo restante
        self.state['remaining'] = self.get_current_duration()
        self.state['running'] = False
        
        return self.state['mode']
    
    def start(self):
        """Inicia o timer"""
        self.state['running'] = True
    
    def pause(self):
        """Pausa o timer"""
        self.state['running'] = False
    
    def reset(self):
        """Redefine o timer para estado inicial"""
        self.state['mode'] = 'work'
        self.state['remaining'] = self.config['work']
        self.state['running'] = False
        self.state['cycleCount'] = 0
    
    def get_state(self):
        """
        Retorna uma cópia do estado atual
        
        Returns:
            dict: Cópia do estado interno
        """
        return self.state.copy()
