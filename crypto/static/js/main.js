/**
 * main.js - Entry point for the video streaming application
 * Coordinates all modules and initializes the application
 */

document.addEventListener("DOMContentLoaded", function () {
  console.log("Video Streaming App Initializing...");

  // Import and initialize all modules
  initializeNetworkManager();
  initializeCameraControls();
  initializeStatusManager();
  initializePerformanceMonitor();
  initializeUIControls();

  // Start periodic status checks
  startStatusPolling();

  console.log("App initialized successfully!");
});

// Global state object shared across modules
window.appState = {
  isStreaming: false,
  cameraActive: false,
  currentFPS: 0,
  serverStatus: "unknown",
  networkUrl: window.location.origin,
  // DOM elements will be populated by modules
  elements: {},
};

// Status polling interval
let statusPollInterval;

/**
 * Initialize network manager and get initial network info
 */
function initializeNetworkManager() {
  console.log("Initializing Network Manager...");

  // Set up network status listeners
  window.addEventListener("online", () => {
    console.log("Network: Back online");
    window.appState.networkStatus = "online";
  });

  window.addEventListener("offline", () => {
    console.log("Network: Connection lost");
    window.appState.networkStatus = "offline";
  });

  // Get initial network info
  fetchNetworkInfo();
}

/**
 * Start periodic status polling
 */
function startStatusPolling() {
  // Clear any existing interval
  if (statusPollInterval) {
    clearInterval(statusPollInterval);
  }

  // Check camera status every 5 seconds
  statusPollInterval = setInterval(() => {
    if (window.appState.cameraActive || window.appState.isStreaming) {
      checkCameraStatus();
    }
  }, 5000);

  // Also check when tab becomes visible
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && window.appState.isStreaming) {
      refreshVideoStream();
    }
  });
}

/**
 * Utility function to refresh video stream
 */
function refreshVideoStream() {
  const videoFeed = document.getElementById("video-feed");
  if (videoFeed) {
    const originalSrc = videoFeed.src.split("?")[0];
    videoFeed.src = originalSrc + "?t=" + Date.now();
  }
}

// Export utility functions to window object
window.refreshVideoStream = refreshVideoStream;
window.startStatusPolling = startStatusPolling;
