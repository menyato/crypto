/**
 * uiControls.js - Handles UI controls like fullscreen and notifications
 */

let uiControlsInitialized = false;

/**
 * Initialize UI controls module
 */
function initializeUIControls() {
  if (uiControlsInitialized) return;

  console.log("Initializing UI Controls...");

  // Get DOM elements
  const fullscreenBtn = document.getElementById("fullscreen-btn");

  // Store in global state
  window.appState.elements.fullscreenBtn = fullscreenBtn;

  // Add event listeners
  if (fullscreenBtn) {
    fullscreenBtn.addEventListener("click", toggleFullscreen);
  }

  uiControlsInitialized = true;
}

/**
 * Toggle fullscreen mode
 */
function toggleFullscreen() {
  const videoWrapper = document.querySelector(".video-wrapper");
  if (!videoWrapper) return;

  if (!document.fullscreenElement) {
    // Enter fullscreen
    if (videoWrapper.requestFullscreen) {
      videoWrapper.requestFullscreen();
    } else if (videoWrapper.webkitRequestFullscreen) {
      videoWrapper.webkitRequestFullscreen();
    } else if (videoWrapper.msRequestFullscreen) {
      videoWrapper.msRequestFullscreen();
    }

    showNotification("Entered fullscreen mode", "info");
  } else {
    // Exit fullscreen
    if (document.exitFullscreen) {
      document.exitFullscreen();
    } else if (document.webkitExitFullscreen) {
      document.webkitExitFullscreen();
    } else if (document.msExitFullscreen) {
      document.msExitFullscreen();
    }

    showNotification("Exited fullscreen mode", "info");
  }
}

/**
 * Show notification to user
 * @param {string} message - Notification message
 * @param {string} type - Notification type: 'success', 'error', 'info'
 */
function showNotification(message, type = "info") {
  // Remove existing notification
  const existingNotification = document.querySelector(".notification");
  if (existingNotification) {
    existingNotification.remove();
  }

  // Create notification element
  const notification = document.createElement("div");
  notification.className = `notification notification-${type}`;

  // Set icon based on type
  let icon;
  switch (type) {
    case "success":
      icon = "✓";
      break;
    case "error":
      icon = "✗";
      break;
    default:
      icon = "ℹ";
  }

  notification.innerHTML = `
    <span class="notification-icon">${icon}</span>
    <span class="notification-text">${message}</span>
  `;

  // Add styles
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: ${
      type === "success" ? "#2ed573" : type === "error" ? "#ff4757" : "#3742fa"
    };
    color: white;
    padding: 15px 25px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    gap: 15px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    z-index: 1000;
    animation: slideIn 0.3s ease;
    font-weight: 500;
    max-width: 400px;
    word-break: break-word;
  `;

  // Add CSS animation if not already present
  if (!document.querySelector("#notification-styles")) {
    const style = document.createElement("style");
    style.id = "notification-styles";
    style.textContent = `
      @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
      }
      @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
      }
    `;
    document.head.appendChild(style);
  }

  // Add to document
  document.body.appendChild(notification);

  // Auto-remove after 3 seconds
  setTimeout(() => {
    notification.style.animation = "slideOut 0.3s ease";
    setTimeout(() => {
      if (notification.parentNode) {
        notification.remove();
      }
    }, 300);
  }, 3000);
}

// Export functions to window object
window.initializeUIControls = initializeUIControls;
window.toggleFullscreen = toggleFullscreen;
window.showNotification = showNotification;
