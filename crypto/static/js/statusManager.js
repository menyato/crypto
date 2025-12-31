/**
 * statusManager.js - Manages status indicators and updates
 */

let statusManagerInitialized = false;

/**
 * Initialize status manager module
 */
function initializeStatusManager() {
  if (statusManagerInitialized) return;

  console.log("Initializing Status Manager...");

  // Get DOM elements
  const statusIndicator = document.getElementById("status-indicator");
  const statusDot = document.querySelector(".status-dot");
  const statusText = document.querySelector(".status-text");
  const serverStatus = document.getElementById("server-status");
  const lastUpdate = document.getElementById("last-update");

  // Store elements in global state
  window.appState.elements.statusDot = statusDot;
  window.appState.elements.statusText = statusText;
  window.appState.elements.serverStatus = serverStatus;
  window.appState.elements.lastUpdate = lastUpdate;

  // Initialize with default status
  updateStatusIndicator("inactive", "Camera Offline");
  updateServerStatus("Inactive");

  statusManagerInitialized = true;
}

/**
 * Update camera status indicator
 * @param {string} status - Status type: 'active', 'inactive', 'starting', 'stopping', 'error'
 * @param {string} message - Status message to display
 */
function updateStatusIndicator(status, message) {
  const { statusDot, statusText } = window.appState.elements;

  if (!statusDot || !statusText) return;

  // Remove all status classes
  statusDot.classList.remove("active", "starting", "stopping", "error");

  // Set status-specific styles
  switch (status) {
    case "active":
      statusDot.classList.add("active");
      statusDot.style.background = "#2ed573";
      break;
    case "starting":
    case "stopping":
      statusDot.classList.add(status);
      statusDot.style.background = "#ffa502";
      break;
    case "error":
      statusDot.classList.add("error");
      statusDot.style.background = "#ff4757";
      break;
    default: // inactive
      statusDot.style.background = "#ff4757";
  }

  // Update text
  if (message) {
    statusText.textContent = message;
  }

  // Store in app state
  window.appState.cameraStatus = status;
}

/**
 * Update server status display
 * @param {string} status - Server status
 */
function updateServerStatus(status) {
  const serverStatusElement = window.appState.elements.serverStatus;
  if (!serverStatusElement) return;

  serverStatusElement.textContent = status;

  // Color code the status
  switch (status.toLowerCase()) {
    case "active":
      serverStatusElement.style.color = "#2ed573";
      break;
    case "error":
      serverStatusElement.style.color = "#ff4757";
      break;
    case "inactive":
      serverStatusElement.style.color = "#ffa502";
      break;
    default:
      serverStatusElement.style.color = "#ffffff";
  }

  // Store in app state
  window.appState.serverStatus = status;
}

/**
 * Update timestamp display
 */
function updateTimestamp() {
  const lastUpdateElement = window.appState.elements.lastUpdate;
  if (!lastUpdateElement) return;

  const now = new Date();
  lastUpdateElement.textContent = now.toLocaleTimeString();
}

// Export functions to window object
window.initializeStatusManager = initializeStatusManager;
window.updateStatusIndicator = updateStatusIndicator;
window.updateServerStatus = updateServerStatus;
window.updateTimestamp = updateTimestamp;
