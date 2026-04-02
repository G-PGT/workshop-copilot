"""
Testes unitários para a classe PomodoroTimer (core.py)
Cobre todos os métodos e transições de estado
"""

import pytest


class TestPomodoroTimerInitialization:
    """Testes de inicialização do timer"""
    
    def test_timer_initializes_with_work_mode(self, new_timer):
        """Timer deve iniciar em modo 'work'"""
        assert new_timer.state['mode'] == 'work'
    
    def test_timer_initializes_with_correct_duration(self, new_timer, config):
        """Timer deve iniciar com duração correta de trabalho"""
        assert new_timer.state['remaining'] == config['work']
    
    def test_timer_initializes_not_running(self, new_timer):
        """Timer não deve estar rodando no início"""
        assert new_timer.state['running'] is False
    
    def test_timer_initializes_with_zero_cycles(self, new_timer):
        """Contagem de ciclos deve ser zero no início"""
        assert new_timer.state['cycleCount'] == 0


class TestPomodoroTimerDuration:
    """Testes de duração do timer"""
    
    def test_get_current_duration_work(self, new_timer, config):
        """Deve retornar duração correta para modo work"""
        new_timer.state['mode'] = 'work'
        assert new_timer.get_current_duration() == config['work']
    
    def test_get_current_duration_short_break(self, new_timer, config):
        """Deve retornar duração correta para pausa curta"""
        new_timer.state['mode'] = 'short_break'
        assert new_timer.get_current_duration() == config['short_break']
    
    def test_get_current_duration_long_break(self, new_timer, config):
        """Deve retornar duração correta para pausa longa"""
        new_timer.state['mode'] = 'long_break'
        assert new_timer.get_current_duration() == config['long_break']


class TestPomodoroTimerTick:
    """Testes do método tick"""
    
    def test_tick_when_not_running(self, new_timer):
        """Tick deve retornar False quando timer não está rodando"""
        result = new_timer.tick(1)
        assert result is False
        assert new_timer.state['remaining'] == new_timer.config['work']
    
    def test_tick_decreases_remaining_time(self, new_timer):
        """Tick deve diminuir tempo restante"""
        new_timer.state['running'] = True
        initial = new_timer.state['remaining']
        new_timer.tick(5)
        assert new_timer.state['remaining'] == initial - 5
    
    def test_tick_indicates_completed_cycle(self, new_timer):
        """Tick deve retornar True quando ciclo completa"""
        new_timer.state['running'] = True
        new_timer.state['remaining'] = 5
        result = new_timer.tick(10)
        assert result is True
        assert new_timer.state['remaining'] == 0
    
    def test_tick_does_not_go_below_zero(self, new_timer):
        """Tempo restante não deve ficar negativo"""
        new_timer.state['running'] = True
        new_timer.state['remaining'] = 5
        new_timer.tick(100)
        assert new_timer.state['remaining'] == 0


class TestPomodoroTimerCompleteCycle:
    """Testes da transição de ciclos"""
    
    def test_complete_cycle_work_to_short_break(self, new_timer):
        """Ciclo 1-3: work -> short_break"""
        new_timer.state['mode'] = 'work'
        new_timer.state['cycleCount'] = 0
        mode = new_timer.complete_cycle()
        assert mode == 'short_break'
        assert new_timer.state['cycleCount'] == 1
    
    def test_complete_cycle_work_to_long_break_at_cycle_4(self, new_timer):
        """Ciclo 4: work -> long_break"""
        new_timer.state['mode'] = 'work'
        new_timer.state['cycleCount'] = 3  # Próximo será o 4º
        mode = new_timer.complete_cycle()
        assert mode == 'long_break'
        assert new_timer.state['cycleCount'] == 4
    
    def test_complete_cycle_short_break_to_work(self, new_timer):
        """short_break -> work"""
        new_timer.state['mode'] = 'short_break'
        mode = new_timer.complete_cycle()
        assert mode == 'work'
    
    def test_complete_cycle_long_break_to_work(self, new_timer):
        """long_break -> work"""
        new_timer.state['mode'] = 'long_break'
        mode = new_timer.complete_cycle()
        assert mode == 'work'
    
    def test_complete_cycle_resets_remaining_time(self, new_timer, config):
        """Complete cycle deve resetar tempo restante"""
        new_timer.state['mode'] = 'work'
        new_timer.state['remaining'] = 100
        new_timer.complete_cycle()
        assert new_timer.state['remaining'] == config['short_break']
    
    def test_complete_cycle_stops_timer(self, new_timer):
        """Complete cycle deve parar o timer"""
        new_timer.state['running'] = True
        new_timer.complete_cycle()
        assert new_timer.state['running'] is False


class TestPomodoroTimerControls:
    """Testes dos controles start/pause/reset"""
    
    def test_start_sets_running_true(self, new_timer):
        """Start deve ativar o timer"""
        new_timer.start()
        assert new_timer.state['running'] is True
    
    def test_pause_sets_running_false(self, new_timer):
        """Pause deve desativar o timer"""
        new_timer.state['running'] = True
        new_timer.pause()
        assert new_timer.state['running'] is False
    
    def test_reset_to_initial_state(self, new_timer, config):
        """Reset deve retornar ao estado inicial"""
        new_timer.state['mode'] = 'long_break'
        new_timer.state['remaining'] = 100
        new_timer.state['running'] = True
        new_timer.state['cycleCount'] = 10
        
        new_timer.reset()
        
        assert new_timer.state['mode'] == 'work'
        assert new_timer.state['remaining'] == config['work']
        assert new_timer.state['running'] is False
        assert new_timer.state['cycleCount'] == 0


class TestPomodoroTimerGetState:
    """Testes do método get_state"""
    
    def test_get_state_returns_copy(self, new_timer):
        """get_state deve retornar cópia, não referência"""
        state1 = new_timer.get_state()
        state2 = new_timer.get_state()
        
        state1['cycleCount'] = 999
        assert state2['cycleCount'] == 0


class TestPomodoroTimerIntegration:
    """Testes de integração do ciclo completo"""
    
    def test_full_pomodoro_cycle_4_times(self, new_timer, config):
        """Teste de um ciclo Pomodoro completo (4 iterações)"""
        for i in range(4):
            # Modo work
            assert new_timer.state['mode'] == 'work'
            new_timer.state['running'] = True
            new_timer.tick(config['work'] + 1)
            # Completar ciclo manualmente (tick só retorna True)
            new_timer.complete_cycle()
            assert new_timer.state['cycleCount'] == i + 1
            
            # Pausa
            if i < 3:
                assert new_timer.state['mode'] == 'short_break'
                new_timer.state['remaining'] = 0
                new_timer.complete_cycle()
            else:
                assert new_timer.state['mode'] == 'long_break'
                new_timer.reset()
