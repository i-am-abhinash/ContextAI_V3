const { app, BrowserWindow, dialog, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let pythonProcess;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    }
  });

  // Load the Vite dev server during development with retry logic
  const loadDevServer = () => {
    mainWindow.loadURL('http://localhost:1420').catch((err) => {
      console.log('Failed to load dev server, retrying in 1s...');
      setTimeout(loadDevServer, 1000);
    });
  };
  loadDevServer();

  mainWindow.on('closed', function () {
    mainWindow = null;
  });

  // Setup IPC handler for opening directory picker
  ipcMain.handle('dialog:openDirectory', async () => {
    const result = await dialog.showOpenDialog(mainWindow, {
      properties: ['openDirectory']
    });
    return result.filePaths[0]; // Returns the path or undefined if canceled
  });
  
  const { shell } = require('electron');
  ipcMain.handle('dialog:revealInFolder', async (event, filePath) => {
    shell.showItemInFolder(filePath);
    return true;
  });
  
  ipcMain.handle('dialog:openFile', async (event, filePath) => {
    await shell.openPath(filePath);
    return true;
  });
}

function startPythonServer() {
  const pythonPath = path.join(__dirname, '..', 'venv', 'Scripts', 'python.exe');
  const scriptPath = path.join(__dirname, '..', 'cmd', 'windows', 'server.py');
  
  console.log('Starting Python Backend...');
  pythonProcess = spawn(pythonPath, [scriptPath]);
  
  pythonProcess.stdout.on('data', (data) => {
    console.log(`[Python]: ${data}`);
  });
  
  pythonProcess.stderr.on('data', (data) => {
    console.error(`[Python ERROR]: ${data}`);
  });
}

app.on('ready', () => {
  startPythonServer();
  // Wait a moment for FastAPI to start before showing the window
  setTimeout(createWindow, 2000);
});

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

app.on('will-quit', () => {
  if (pythonProcess) {
    console.log('Killing Python Backend...');
    pythonProcess.kill();
  }
});
