export const revealInFolder = async (path: string) => {
  try {
    const { ipcRenderer } = (window as any).require('electron');
    await ipcRenderer.invoke('dialog:revealInFolder', path);
  } catch (e) {
    console.error("Failed to reveal in folder:", e);
  }
};

export const openFile = async (path: string) => {
  try {
    const { ipcRenderer } = (window as any).require('electron');
    await ipcRenderer.invoke('dialog:openFile', path);
  } catch (e) {
    console.error("Failed to open file:", e);
  }
};
