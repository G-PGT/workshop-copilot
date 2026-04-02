// Estado do timer Pomodoro
// Gerencia o cronômetro, modo de trabalho e intervalo de pausa
let timerState = {
  mode: 'work',           // 'work' | 'short_break' | 'long_break'
  remaining: 25 * 60,     // Tempo restante em segundos
  running: false,         // Se o timer está em execução
  cycleCount: 0,          // Número de ciclos completados
  startTime: null,        // Timestamp do início do ticker
  pausedTime: 0           // Tempo total pausado (para corriger drift)
};

// Configuração de durações (em segundos)
// Pode ser customizado através de uma API POST /api/settings
const config = {
  work: 25 * 60,          // 25 minutos de trabalho
  short_break: 5 * 60,    // 5 minutos de pausa curta
  long_break: 15 * 60,    // 15 minutos de pausa longa
  cycles_before_long: 4   // Número de ciclos antes de pausa longa
};

// Elementos do DOM
const startBtn = document.getElementById('start-btn');
const resetBtn = document.getElementById('reset-btn');
const timeDisplay = document.getElementById('time-display');
const statusDisplay = document.getElementById('status');
const timerRing = document.getElementById('timer-ring');
const completedDisplay = document.getElementById('completed-sessions');
const sombrero = document.getElementById('sombrero');
const fiestaBtn = document.getElementById('fiesta-btn');

let isFiesta = false; // contrôle le sombrero animation

const focusedDisplay = document.getElementById('focused-minutes');

// Estado local da sessão (para estatísticas)
let sessionData = {
  sessionsCompleted: 0,   // Número total de sessões completadas hoje
  focusedMinutes: 0       // Total de minutos focados hoje
};

/**
 * Formata segundos em formato MM:SS
 * @param {number} seconds - Tempo em segundos
 * @returns {string} Formato MM:SS
 */
function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

/**
 * Atualiza a exibição do timer no DOM
 */
function updateDisplay() {
  timeDisplay.textContent = formatTime(timerState.remaining);
  
  // Atualizar o progresso do anel circular
  const totalSeconds = getCurrentDuration();
  const percentComplete = (totalSeconds - timerState.remaining) / totalSeconds * 100;
  const degrees = (percentComplete / 100) * 360;
  timerRing.style.background = `conic-gradient(#5b65ff 0deg, #5b65ff ${degrees}deg, #e7e9ff ${degrees}deg, #e7e9ff 360deg)`;
}

/**
 * Obtém a duração total do modo atual
 * @returns {number} Duração em segundos
 */
function getCurrentDuration() {
  if (timerState.mode === 'work') return config.work;
  if (timerState.mode === 'short_break') return config.short_break;
  if (timerState.mode === 'long_break') return config.long_break;
  return config.work;
}

/**
 * Atualiza o modo de trabalho para o próximo
 * Transição: work -> short_break/long_break -> work -> ...
 */
function nextMode() {
  if (timerState.mode === 'work') {
    // Ao terminar trabalho, contar como ciclo completo
    timerState.cycleCount++;
    sessionData.sessionsCompleted++;
    sessionData.focusedMinutes += config.work / 60;
    
    // Pausa longa após cada 4 ciclos, senão pausa curta
    if (timerState.cycleCount % config.cycles_before_long === 0) {
      timerState.mode = 'long_break';
    } else {
      timerState.mode = 'short_break';
    }
  } else {
    // Após qualquer pausa, voltar ao modo trabalho
    timerState.mode = 'work';
  }
}

/**
 * Inicia ou pausa o timer
 */
function toggleTimer() {
  if (timerState.running) {
    // Pausar
    timerState.running = false;
    startBtn.textContent = 'Continuar';
    statusDisplay.textContent = 'Pausado';
  } else {
    // Iniciar
    timerState.running = true;
    timerState.startTime = Date.now() - timerState.pausedTime;
    startBtn.textContent = 'Pausar';
    statusDisplay.textContent = timerState.mode === 'work' ? 'Trabalhando' : 'Descansando';
    tick();
  }
}

/**
 * Reicia o timer e retorna ao modo trabalho
 */
function resetTimer() {
  timerState.running = false;
  timerState.mode = 'work';
  timerState.remaining = config.work;
  timerState.pausedTime = 0;
  timerState.startTime = null;
  
  startBtn.textContent = 'Iniciar';
  statusDisplay.textContent = 'Pronto';
  
  updateDisplay();
}

/**
 * Função principal de tick do timer
 * Chama a cada 100ms para manter precisão
 */
function tick() {
  // Calcular tempo decorrido usando Date.now() para evitar drift
  const elapsed = Date.now() - timerState.startTime;
  const newRemaining = getCurrentDuration() - Math.floor(elapsed / 1000);
  
  if (newRemaining <= 0) {
    // Timer terminado
    timerState.remaining = 0;
    updateDisplay();
    
    // Transicionar para próxima fase
    nextMode();
    timerState.remaining = getCurrentDuration();
    timerState.pausedTime = 0;
    timerState.startTime = null;
    timerState.running = false;
    
    updateDisplay();
    updateStats();
    statusDisplay.textContent = 'Sessão terminada!';
    startBtn.textContent = 'Iniciar';
    
    // TODO: Trigger de "chanson étrange" aqui (Sprint 5)
    // TODO: Trigger de animação sombrero (Sprint 6)
  } else {
    timerState.remaining = newRemaining;
    updateDisplay();
    
    // Continuar ticking se ainda em execução
    if (timerState.running) {
      requestAnimationFrame(tick);
    }
  }
}

/**
 * Atualiza as estatísticas exibidas no DOM
 */
function updateStats() {
  completedDisplay.textContent = sessionData.sessionsCompleted;
  focusedDisplay.textContent = Math.floor(sessionData.focusedMinutes);
}

/**
 * Carrega as estatísticas do localStorage (persistência local)
 */
function loadStats() {
  const saved = localStorage.getItem('pomodoroStats');
  if (saved) {
    const data = JSON.parse(saved);
    sessionData.sessionsCompleted = data.sessionsCompleted || 0;
    sessionData.focusedMinutes = data.focusedMinutes || 0;
  }
  updateStats();
}

/**
 * Salva as estatísticas no localStorage
 */
function saveStats() {
  localStorage.setItem('pomodoroStats', JSON.stringify(sessionData));
}

const confettiContainer = document.getElementById('confetti-container');

function setFiesta(enabled) {
  isFiesta = enabled;
  if (isFiesta) {
    sombrero.classList.add('fiestay');
    fiestaBtn.textContent = 'Fiesta ON';
    launchConfetti();
    createTrumpets();
  } else {
    sombrero.classList.remove('fiestay');
    fiestaBtn.textContent = 'Mode Fiesta';
  }
}

fiestaBtn.addEventListener('click', () => {
  setFiesta(!isFiesta);
});

function launchConfetti() {
  // genere quelques confettis colorés
  const colors = ['#FF4D4F', '#FFD666', '#73D13D', '#40A9FF', '#9254DE'];
  const count = 40;
  for (let i = 0; i < count; i++) {
    const piece = document.createElement('div');
    piece.className = 'confetti-piece';
    piece.style.background = colors[Math.floor(Math.random() * colors.length)];
    const left = Math.random() * window.innerWidth;
    piece.style.left = `${left}px`;
    piece.style.top = `${Math.random() * 20}px`;
    const drift = (Math.random() - 0.5) * 120;
    piece.style.setProperty('--confetti-dx', `${drift}px`);
    piece.style.animationDelay = `${Math.random() * 0.3}s`;
    piece.style.opacity = '1';
    confettiContainer.appendChild(piece);
    setTimeout(() => { piece.remove(); }, 2200);
  }
}

function createTrumpets() {
  const trumpetNames = ['🎺', '📯', '🎷'];
  const count = Math.floor(Math.random() * 5) + 3; // 3 à 7 trompettes
  for (let i = 0; i < count; i++) {
    const trumpet = document.createElement('div');
    trumpet.className = 'trumpet';
    trumpet.textContent = trumpetNames[Math.floor(Math.random() * trumpetNames.length)];
    trumpet.style.top = `${Math.random() * 180 + 20}px`;
    trumpet.style.animationDelay = `${i * 0.1}s`;
    confettiContainer.appendChild(trumpet);
    setTimeout(() => { trumpet.remove(); }, 2000);
  }
}


// Listeners de botões
startBtn.addEventListener('click', toggleTimer);
resetBtn.addEventListener('click', resetTimer);

// Carregar estatísticas ao iniciar
loadStats();

// Atualizar exibição inicial
updateDisplay();

// Salvar estatísticas a cada mudança (Sprint 3 pode sincronizar com API)
setInterval(saveStats, 5000);
