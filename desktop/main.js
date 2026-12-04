// Casco de desktop (Electron) para o Rougue Pato.
// O jogo em si continua todo no index.html (na raiz do projeto).
const { app, BrowserWindow, Menu } = require('electron');
const path = require('path');

// Sons funcionam sem precisar de clique antes
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

// Só uma janela do jogo por vez
if (!app.requestSingleInstanceLock()) app.quit();

let win;
function criarJanela() {
  win = new BrowserWindow({
    width: 1280,
    height: 720,
    useContentSize: true,
    backgroundColor: '#0d1511',
    title: 'Rougue Pato',
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      devTools: !app.isPackaged, // DevTools só durante o desenvolvimento
    },
  });
  win.setAspectRatio(16 / 9);
  Menu.setApplicationMenu(null);
  win.loadFile(path.join(__dirname, '..', 'index.html'));

  // F11 alterna tela cheia
  win.webContents.on('before-input-event', (e, input) => {
    if (input.type === 'keyDown' && input.key === 'F11') {
      win.setFullScreen(!win.isFullScreen());
      e.preventDefault();
    }
  });
  // Bloqueia navegação para fora do jogo
  win.webContents.on('will-navigate', (e) => e.preventDefault());
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
}

app.whenReady().then(criarJanela);
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.on('window-all-closed', () => app.quit());
