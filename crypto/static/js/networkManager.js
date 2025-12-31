/**
 * networkManager.js - Handles network information and camera status checks
 */

let networkManagerInitialized = false;

/**
 * Initialize network manager module
 */
function initializeNetworkManager() {
  if (networkManagerInitialized) return;
  
  console.log("Initializing Network Manager...");
  
  // Get DOM elements
  const networkUrl = document.getElementById("network-url");
  const currentIp = document.getElementById("current-ip");
  const connectionInfo = document.getElementById("connection-info");
  
  // Store in global state
  window.appState.elements.networkUrl = networkUrl;
  window.appState.elements.currentIp = currentIp;
  window.appState.elements.connectionInfo = connectionInfo;
  
  // Set initial network info
  updateNetworkInfo();
  
  // Set up network status listeners
  setupNetworkStatusListeners();
  
  networkManagerInitialized = true;
}

/**
 * Fetch and update network information from server
 */
async function fetchNetworkInfo() {
  try {
    const response = await fetch("/camera_info");
    const data = await response.json();
    
    const url = window.location.origin;
    const { networkUrl, currentIp } = window.appState.elements;
    
    if (networkUrl) {
      networkUrl.textContent = url;
    }
    
    if (currentIp) {
      currentIp.textContent = url.replace("http://", "");
    }
    
    // Store in app state
    window.appState.networkUrl = url;
    
  } catch (error) {
    console.error("Error fetching network info:", error);
    
    const { networkUrl } = window.appState.elements;
    if (networkUrl) {
      networkUrl.textContent = "Error loading URL";
    }
  }
}

/**
 * Check camera status from server
 */
async function checkCameraStatus() {
  try {
    const response = await fetch("/camera_status");
    const data = await response.json();
    
    // Update app state
    window.appState.cameraActive = data.active;
    window.appState.hasFrame = data.has_frame;
    
    // Update status indicators
    if (window.updateStatusIndicator) {
      const status = data.active ? 'active' : 'inactive';
      const message = data.active ? 'Streaming' : 'Camera Offline';
      window.updateStatusIndicator(status, message);
    }
    
    if (window.updateServerStatus) {
      window.updateServerStatus(data.active ? 'Active' : 'Inactive');
    }
    
    // Update button states
    updateButtonStates(data.active);
    
  } catch (error) {
    console.error("Error checking camera status:", error);
    
    if (window.updateStatusIndicator) {
      window.updateStatusIndicator('error', 'Connection Error');
    }
    
    if (window.updateServerStatus) {
      window.updateServerStatus('Error');
    }
  }
}

/**
 * Update button states based on camera status
 * @param {boolean} isActive - Whether camera is active
 */
function updateButtonStates(isActive) {
  const { startBtn, stopBtn, refreshBtn } = window.appState.elements;
  
  if (startBtn) startBtn.disabled = isActive;
  if (stopBtn) stopBtn.disabled = !isActive;
  if (refreshBtn) refreshBtn.disabled = !isActive;
}

/**
 * Set up network status event listeners
 */
function setupNetworkStatusListeners() {
  const { connectionInfo } = window.appState.elements;
  
  window.addEventListener("online", () => {
    window.appState.networkStatus = 'online';
    
    if (connectionInfo) {
      connectionInfo.innerHTML = '<i class="fas fa-wifi"></i> Connected';
      connectionInfo.style.color = "#2ed573";
    }
    
    if (window.showNotification) {
      window.showNotification("Back online", "success");
    }
    
    // Refresh camera status when back online
    setTimeout(checkCameraStatus, 1000);
  });
  
  window.addEventListener("offline", () => {
    window.appState.networkStatus = 'offline';
    
    if (connectionInfo) {
      connectionInfo.innerHTML = '<i class="fas fa-wifi-slash"></i> Offline';
      connectionInfo.style.color = "#ff4757";
    }
    
    if (window.showNotification) {
      window.showNotification("Connection lost", "error");
    }
  });
}

// Export functions to window object
window.initializeNetworkManager = initializeNetworkManager;
window.fetchNetworkInfo = fetchNetworkInfo;
window.checkCameraStatus = checkCameraStatus;
window.updateButtonStates = updateButtonStates;