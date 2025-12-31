/**
 * cameraControls.js - Handles camera start/stop/refresh operations
 */

let cameraControlsInitialized = false;

/**
 * Initialize camera controls module
 */
function initializeCameraControls() {
  if (cameraControlsInitialized) return;
  
  console.log("Initializing Camera Controls...");
  
  // Get DOM elements
  const startBtn = document.getElementById("start-btn");
  const stopBtn = document.getElementById("stop-btn");
  const refreshBtn = document.getElementById("refresh-btn");
  const videoFeed = document.getElementById("video-feed");
  
  // Store elements in global state
  window.appState.elements.startBtn = startBtn;
  window.appState.elements.stopBtn = stopBtn;
  window.appState.elements.refreshBtn = refreshBtn;
  window.appState.elements.videoFeed = videoFeed;
  
  // Add event listeners
  if (startBtn) {
    startBtn.addEventListener("click", startCamera);
  }
  
  if (stopBtn) {
    stopBtn.addEventListener("click", stopCamera);
  }
  
  if (refreshBtn) {
    refreshBtn.addEventListener("click", handleRefreshStream);
  }
  
  cameraControlsInitialized = true;
}

/**
 * Start camera streaming
 */
async function startCamera() {
  const { startBtn, stopBtn, refreshBtn } = window.appState.elements;
  
  // Update UI state
  startBtn.disabled = true;
  stopBtn.disabled = false;
  refreshBtn.disabled = false;
  
  // Update status
  if (window.updateStatusIndicator) {
    window.updateStatusIndicator('starting', 'Starting camera...');
  }
  
  try {
    const response = await fetch("/start_camera", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    });
    
    const data = await response.json();
    
    if (data.success) {
      // Update app state
      window.appState.isStreaming = true;
      window.appState.cameraActive = true;
      
      // Update UI
      if (window.updateStatusIndicator) {
        window.updateStatusIndicator('active', 'Streaming');
      }
      
      // Show notification
      if (window.showNotification) {
        window.showNotification(data.message || "Camera started successfully", "success");
      }
      
      // Refresh stream after delay
      setTimeout(() => {
        window.refreshVideoStream();
        
        // Start performance monitoring
        if (window.startEnhancedFpsCounter) {
          window.startEnhancedFpsCounter();
        }
      }, 500);
      
    } else {
      // Handle failure
      startBtn.disabled = false;
      stopBtn.disabled = true;
      
      if (window.updateStatusIndicator) {
        window.updateStatusIndicator('inactive', 'Failed to start');
      }
      
      if (window.showNotification) {
        window.showNotification(data.message || "Failed to start camera", "error");
      }
    }
    
  } catch (error) {
    console.error("Error starting camera:", error);
    
    // Reset UI on error
    startBtn.disabled = false;
    stopBtn.disabled = true;
    
    if (window.updateStatusIndicator) {
      window.updateStatusIndicator('error', 'Connection error');
    }
    
    if (window.showNotification) {
      window.showNotification("Network error starting camera", "error");
    }
  }
}

/**
 * Stop camera streaming
 */
async function stopCamera() {
  const { startBtn, stopBtn } = window.appState.elements;
  
  // Update UI state
  startBtn.disabled = false;
  stopBtn.disabled = true;
  
  // Update status
  if (window.updateStatusIndicator) {
    window.updateStatusIndicator('stopping', 'Stopping camera...');
  }
  
  try {
    const response = await fetch("/stop_camera", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    });
    
    const data = await response.json();
    
    if (data.success) {
      // Update app state
      window.appState.isStreaming = false;
      window.appState.cameraActive = false;
      
      // Update UI
      if (window.updateStatusIndicator) {
        window.updateStatusIndicator('inactive', 'Camera stopped');
      }
      
      if (window.showNotification) {
        window.showNotification("Camera stopped", "info");
      }
    }
    
  } catch (error) {
    console.error("Error stopping camera:", error);
    
    if (window.showNotification) {
      window.showNotification("Error stopping camera", "error");
    }
  }
}

/**
 * Handle stream refresh
 */
function handleRefreshStream() {
  window.refreshVideoStream();
  
  if (window.showNotification) {
    window.showNotification("Stream refreshed", "info");
  }
}

// Export functions to window object
window.initializeCameraControls = initializeCameraControls;
window.startCamera = startCamera;
window.stopCamera = stopCamera;
window.handleRefreshStream = handleRefreshStream;