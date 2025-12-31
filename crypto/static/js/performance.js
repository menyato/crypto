/**
 * performance.js - Handles FPS counting and performance monitoring
 */

let performanceMonitor = {
  fpsHistory: [],
  frameCount: 0,
  lastFrameTime: 0,
  averageFPS: 0,
  maxFPS: 0,
  minFPS: Infinity,
  lastImageSrc: "",
  fpsUpdateInterval: null,
};

let performanceInitialized = false;

/**
 * Initialize performance monitor module
 */
function initializePerformanceMonitor() {
  if (performanceInitialized) return;

  console.log("Initializing Performance Monitor...");

  // Get DOM elements
  const fpsDisplay = document.getElementById("fps-display");
  window.appState.elements.fpsDisplay = fpsDisplay;

  // Initialize FPS display
  updateFPSDisplay(0);

  // Start basic FPS counter
  startBasicFpsCounter();

  performanceInitialized = true;
}

/**
 * Start enhanced FPS counter (monitors actual image changes)
 */
function startEnhancedFpsCounter() {
  const videoFeed = document.getElementById("video-feed");
  if (!videoFeed) return;

  // Reset performance monitor
  performanceMonitor.frameCount = 0;
  performanceMonitor.lastFrameTime = Date.now();
  performanceMonitor.lastImageSrc = "";

  // Clear existing observer if any
  if (performanceMonitor.observer) {
    performanceMonitor.observer.disconnect();
  }

  // Create mutation observer to detect image changes
  performanceMonitor.observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
      if (mutation.type === "attributes" && mutation.attributeName === "src") {
        const currentSrc = videoFeed.src;
        if (currentSrc !== performanceMonitor.lastImageSrc) {
          performanceMonitor.frameCount++;
          performanceMonitor.lastImageSrc = currentSrc;

          // Calculate FPS every second
          const currentTime = Date.now();
          if (currentTime - performanceMonitor.lastFrameTime >= 1000) {
            const fps =
              (performanceMonitor.frameCount * 1000) /
              (currentTime - performanceMonitor.lastFrameTime);

            updatePerformanceStats(fps);
            updateFPSDisplay(fps);

            // Reset counters
            performanceMonitor.frameCount = 0;
            performanceMonitor.lastFrameTime = currentTime;
          }
        }
      }
    });
  });

  // Start observing
  performanceMonitor.observer.observe(videoFeed, {
    attributes: true,
    attributeFilter: ["src"],
  });

  // Also check server-side performance periodically
  startServerPerformancePolling();
}

/**
 * Start basic FPS counter (uses image load events)
 */
function startBasicFpsCounter() {
  const videoFeed = document.getElementById("video-feed");
  if (!videoFeed) return;

  // Count frames using load events
  videoFeed.addEventListener("load", function () {
    performanceMonitor.frameCount++;
  });

  // Update FPS display every second
  if (performanceMonitor.fpsUpdateInterval) {
    clearInterval(performanceMonitor.fpsUpdateInterval);
  }

  performanceMonitor.fpsUpdateInterval = setInterval(() => {
    const now = Date.now();
    const delta = (now - performanceMonitor.lastFrameTime) / 1000;

    if (delta > 0) {
      const fps = Math.round(performanceMonitor.frameCount / delta);
      updatePerformanceStats(fps);
      updateFPSDisplay(fps);
    }

    // Reset counters
    performanceMonitor.frameCount = 0;
    performanceMonitor.lastFrameTime = now;

    // Update timestamp
    if (window.updateTimestamp) {
      window.updateTimestamp();
    }
  }, 1000);
}

/**
 * Update performance statistics
 * @param {number} fps - Current FPS value
 */
function updatePerformanceStats(fps) {
  // Update history
  performanceMonitor.fpsHistory.push(fps);
  if (performanceMonitor.fpsHistory.length > 60) {
    performanceMonitor.fpsHistory.shift();
  }

  // Calculate statistics
  if (performanceMonitor.fpsHistory.length > 0) {
    performanceMonitor.averageFPS =
      performanceMonitor.fpsHistory.reduce((a, b) => a + b, 0) /
      performanceMonitor.fpsHistory.length;
    performanceMonitor.maxFPS = Math.max(...performanceMonitor.fpsHistory);
    performanceMonitor.minFPS = Math.min(...performanceMonitor.fpsHistory);
  }

  // Store in app state
  window.appState.currentFPS = fps;
  window.appState.performanceStats = {
    average: performanceMonitor.averageFPS,
    max: performanceMonitor.maxFPS,
    min: performanceMonitor.minFPS,
  };
}

/**
 * Update FPS display element
 * @param {number} fps - Current FPS value
 */
function updateFPSDisplay(fps) {
  const fpsDisplay = window.appState.elements.fpsDisplay;
  if (!fpsDisplay) return;

  // Determine color based on FPS
  let color;
  if (fps >= 25) {
    color = "#2ed573"; // Green: Good
  } else if (fps >= 15) {
    color = "#ffa502"; // Orange: Okay
  } else {
    color = "#ff4757"; // Red: Poor
  }

  // Update display with enhanced info
  fpsDisplay.innerHTML = `
      <span style="color: ${color}">FPS: ${Math.round(fps)}</span>
      <br>
      <small style="font-size: 0.7em; color: #888">
        Avg: ${Math.round(performanceMonitor.averageFPS)} | 
        Max: ${Math.round(performanceMonitor.maxFPS)} | 
        Min: ${Math.round(performanceMonitor.minFPS)}
      </small>
    `;
}

/**
 * Start polling server for performance data
 */
function startServerPerformancePolling() {
  // Poll every 3 seconds
  setInterval(() => {
    fetch("/performance")
      .then((response) => response.json())
      .then((data) => {
        if (data.streaming_fps > 0) {
          updatePerformanceStats(data.streaming_fps);
          updateFPSDisplay(data.streaming_fps);
        }
      })
      .catch((error) => console.error("Performance check error:", error));
  }, 3000);
}

// Export functions to window object
window.initializePerformanceMonitor = initializePerformanceMonitor;
window.startEnhancedFpsCounter = startEnhancedFpsCounter;
window.updateFPSDisplay = updateFPSDisplay;
