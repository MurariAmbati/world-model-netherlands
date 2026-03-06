/**
 * Preload script - exposes safe APIs to renderer
 */

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('kingdom', {
  // TODO: Add IPC methods for model operations
  version: '0.1.0'
});
