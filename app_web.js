/**
 * AI Posture Guard v2.0 Web - Hybrid Client/Server Orchestrator (app_web.js)
 * -------------------------------------------------------------------------
 * Features zero-error hybrid resilience: tries Python server (8000), and silently
 * falls back to browser-native camera vision (MediaPipe JS) if offline.
 */

document.addEventListener("DOMContentLoaded", () => {
    // Navigation Elements
    const landingView = document.getElementById("landing-page");
    const appView = document.getElementById("app-page");

    const navBtnHome = document.getElementById("nav-btn-home");
    const navBtnFeatures = document.getElementById("nav-btn-features");
    const navBtnHow = document.getElementById("nav-btn-how");
    const navBtnFaq = document.getElementById("nav-btn-faq");
    const navBtnDashboard = document.getElementById("nav-btn-dashboard");
    const btnLaunchApp = document.getElementById("btn-launch-app");
    const heroCtaStart = document.getElementById("hero-cta-start");
    const ctaBottomLaunch = document.getElementById("cta-bottom-launch");
    const btnBackHome = document.getElementById("btn-back-home");
    const logoHomeLink = document.getElementById("logo-home-link");

    // Camera Stream & Viewport Elements
    const mjpegStream = document.getElementById("mjpeg-stream");
    const videoEl = document.getElementById("webcam-video");
    const canvasEl = document.getElementById("output-canvas");
    const cameraPlaceholder = document.getElementById("camera-placeholder");
    
    const btnToggleCamera = document.getElementById("btn-toggle-camera");
    const btnToggleCameraText = document.getElementById("btn-toggle-camera-text");
    const btnPlaceholderStart = document.getElementById("btn-placeholder-start");
    const appStatusIndicator = document.getElementById("app-status-indicator");
    const appStatusText = document.getElementById("app-status-text");

    // Metrics Display Elements
    const metricDist = document.getElementById("metric-dist");
    const metricStatus = document.getElementById("metric-status");
    const metricStageSub = document.getElementById("metric-stage-sub");
    const metricEmoIcon = document.getElementById("metric-emo-icon");
    const metricEmoText = document.getElementById("metric-emo-text");

    // Controls Elements
    const sliderSensitivity = document.getElementById("slider-sensitivity");
    const valSensitivity = document.getElementById("val-sensitivity");
    const sliderCooldown = document.getElementById("slider-cooldown");
    const valCooldown = document.getElementById("val-cooldown");

    const btnCalibrate = document.getElementById("btn-calibrate");
    const btnClearCanvas = document.getElementById("btn-clear-canvas");
    const btnClearCanvasTop = document.getElementById("btn-clear-canvas-top");
    const btnResetDefaults = document.getElementById("btn-reset-defaults");
    const btnToggleSound = document.getElementById("btn-toggle-sound");
    const btnClearLog = document.getElementById("btn-clear-log");
    const terminalLog = document.getElementById("terminal-log");

    // Calculator Widget Elements
    const calcHoursSlider = document.getElementById("calc-hours-slider");
    const calcHoursVal = document.getElementById("calc-hours-val");
    const riskScoreText = document.getElementById("risk-score-text");
    const riskBarFill = document.getElementById("risk-bar-fill");
    const riskRecommendationText = document.getElementById("risk-recommendation-text");

    // App State
    let isCameraRunning = false;
    let mode = "idle"; // "python" or "browser"
    let animFrameId = null;
    let metricsPollInterval = null;
    let localStream = null;
    let lastDist = 0;
    let lastAlertTime = 0;
    let audioEnabled = true;
    let audioCtx = null;

    // Instantiate Browser Fallback Detector
    const browserDetector = new WebPostureDetector((msg) => addLog(msg, "system"));

    // --- NAVIGATION ROUTER ---
    function showLandingPage() {
        appView.classList.add("hidden");
        landingView.classList.remove("hidden");
        window.scrollTo({ top: 0, behavior: "smooth" });
    }

    function showAppDashboard() {
        landingView.classList.add("hidden");
        appView.classList.remove("hidden");
        window.scrollTo({ top: 0, behavior: "smooth" });
        addLog("Switched to Live AI Workspace.", "system");
    }

    btnLaunchApp.addEventListener("click", showAppDashboard);
    heroCtaStart.addEventListener("click", showAppDashboard);
    if (ctaBottomLaunch) ctaBottomLaunch.addEventListener("click", showAppDashboard);
    btnBackHome.addEventListener("click", showLandingPage);
    logoHomeLink.addEventListener("click", (e) => { e.preventDefault(); showLandingPage(); });
    
    navBtnHome.addEventListener("click", showLandingPage);
    navBtnDashboard.addEventListener("click", showAppDashboard);
    
    if (navBtnFeatures) {
        navBtnFeatures.addEventListener("click", () => {
            showLandingPage();
            setTimeout(() => document.getElementById("features")?.scrollIntoView({ behavior: "smooth" }), 100);
        });
    }
    if (navBtnHow) {
        navBtnHow.addEventListener("click", () => {
            showLandingPage();
            setTimeout(() => document.getElementById("how-it-works")?.scrollIntoView({ behavior: "smooth" }), 100);
        });
    }
    if (navBtnFaq) {
        navBtnFaq.addEventListener("click", () => {
            showLandingPage();
            setTimeout(() => document.getElementById("faq")?.scrollIntoView({ behavior: "smooth" }), 100);
        });
    }

    // --- HYBRID CAMERA GUARD INITIALIZATION ---
    async function startCamera() {
        if (isCameraRunning) return;

        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        }

        addLog("Initializing AI Camera Guard...", "system");

        // Try Python server first
        let pythonSuccess = false;
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 1200);
            
            const res = await fetch("http://127.0.0.1:8000/api/start", {
                method: "POST",
                signal: controller.signal
            });
            clearTimeout(timeoutId);

            if (res.ok) {
                const data = await res.json();
                if (data.status === "ok") {
                    pythonSuccess = true;
                    mode = "python";
                    isCameraRunning = true;

                    mjpegStream.src = "http://127.0.0.1:8000/video_feed?" + new Date().getTime();
                    mjpegStream.style.display = "block";
                    videoEl.style.display = "none";
                    cameraPlaceholder.classList.add("hidden");

                    updateUIActive("Python Backend Stream Active");
                    startMetricsPolling();
                }
            }
        } catch (e) {}

        // Fallback to Client-Side Browser AI (MediaPipe JS) silently
        if (!pythonSuccess) {
            try {
                addLog("Connecting to Browser-Native Camera AI...", "system");
                localStream = await navigator.mediaDevices.getUserMedia({
                    video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: "user" },
                    audio: false
                });

                videoEl.srcObject = localStream;
                await videoEl.play();

                mode = "browser";
                isCameraRunning = true;

                mjpegStream.style.display = "none";
                videoEl.style.display = "block";
                cameraPlaceholder.classList.add("hidden");

                updateUIActive("Browser Vision AI Active");
                loopBrowserProcess();
            } catch (err) {
                addLog(`Camera Error: ${err.message}`, "alert");
                alert("Please allow camera access permissions to start monitoring.");
            }
        }
    }

    function stopCamera() {
        if (!isCameraRunning) return;

        isCameraRunning = false;
        if (animFrameId) cancelAnimationFrame(animFrameId);
        stopMetricsPolling();

        if (mode === "python") {
            fetch("http://127.0.0.1:8000/api/stop", { method: "POST" }).catch(() => {});
        }

        if (localStream) {
            localStream.getTracks().forEach(t => t.stop());
            localStream = null;
        }

        mjpegStream.src = "";
        mjpegStream.style.display = "none";
        videoEl.srcObject = null;
        videoEl.style.display = "none";
        cameraPlaceholder.classList.remove("hidden");

        appStatusIndicator.classList.remove("active");
        appStatusText.textContent = "CAMERA IDLE";
        btnToggleCameraText.textContent = "Start Camera Guard";
        btnToggleCamera.classList.replace("btn-secondary", "btn-primary");

        // Reset UI metrics
        metricDist.textContent = "-- cm";
        metricStatus.textContent = "IDLE";
        metricStatus.className = "metric-value text-muted";
        metricStageSub.textContent = "Not Guarding";
        metricEmoIcon.textContent = "😐";
        metricEmoText.textContent = "NEUTRAL";

        addLog("Camera Guard stopped.", "system");
    }

    function updateUIActive(logMsg) {
        appStatusIndicator.classList.add("active");
        appStatusText.textContent = "GUARD ACTIVE";
        btnToggleCameraText.textContent = "Stop Camera Guard";
        btnToggleCamera.classList.replace("btn-primary", "btn-secondary");
        addLog(logMsg, "system");
    }

    // Client-Side Browser AI Processing Loop
    function loopBrowserProcess() {
        if (!isCameraRunning || mode !== "browser") return;

        const thresh = parseInt(sliderSensitivity.value, 10);
        const metrics = browserDetector.processFrame(videoEl, canvasEl, thresh);

        updateMetricsUI({
            distance: metrics.distance,
            posture_stage: metrics.stage,
            emotion_emoji: metrics.emotionEmoji,
            emotion_text: metrics.emotionText
        });

        animFrameId = requestAnimationFrame(loopBrowserProcess);
    }

    // Python Server Metrics Polling Loop
    function startMetricsPolling() {
        stopMetricsPolling();
        metricsPollInterval = setInterval(async () => {
            if (!isCameraRunning || mode !== "python") return;
            try {
                const res = await fetch("http://127.0.0.1:8000/api/metrics");
                const metrics = await res.json();
                updateMetricsUI(metrics);
            } catch (e) {}
        }, 120);
    }

    function stopMetricsPolling() {
        if (metricsPollInterval) {
            clearInterval(metricsPollInterval);
            metricsPollInterval = null;
        }
    }

    const toastWarningCard = document.getElementById("toast-warning-card");

    const toastWarningTitle = document.getElementById("toast-warning-title");
    const toastWarningMsg = document.getElementById("toast-warning-msg");
    const btnCloseToast = document.getElementById("btn-close-toast");

    if (btnCloseToast && toastWarningCard) {
        btnCloseToast.addEventListener("click", () => {
            toastWarningCard.classList.add("hidden");
        });
    }

    function updateMetricsUI(metrics) {
        const dist = Math.round(metrics.distance || 0);
        lastDist = dist;
        metricDist.textContent = dist > 0 ? `${dist} cm` : "-- cm";

        metricEmoIcon.textContent = metrics.emotion_emoji || "😐";
        metricEmoText.textContent = metrics.emotion_text || "NEUTRAL";

        const limitCm = parseInt(sliderSensitivity.value, 10);
        const isBreached = (dist > 0 && dist < limitCm);

        if (isBreached) {
            metricStatus.textContent = "BAD POSTURE";
            metricStatus.className = "metric-value text-rose";
            metricStageSub.textContent = `Breach (< ${limitCm} cm)`;

            // Trigger Right-Side Red Warning Popup Toast ONLY when distance < limit!
            if (toastWarningCard) {
                toastWarningTitle.textContent = "WARNING: TOO CLOSE TO SCREEN!";
                toastWarningMsg.textContent = `Current: ${dist} cm (Limit: ${limitCm} cm). Please lean back!`;
                toastWarningCard.classList.remove("hidden");
            }

            const now = performance.now() / 1000;
            if (now - lastAlertTime >= 4) {
                lastAlertTime = now;
                addLog(`WARNING: Distance breach (${dist}cm < ${limitCm}cm)! Sit upright.`, "alert");
                playAlertSound(880, 0.35);
            }
        } else {
            metricStatus.textContent = "OPTIMAL";
            metricStatus.className = "metric-value text-emerald";
            metricStageSub.textContent = `Safe (≥ ${limitCm} cm)`;

            // Auto-hide Red Warning Popup Toast when posture is safe!
            if (toastWarningCard) toastWarningCard.classList.add("hidden");
        }
    }

    // Synthesized Audio Alerts
    function playAlertSound(freq = 880, duration = 0.2) {
        if (!audioEnabled || !audioCtx) return;
        try {
            if (audioCtx.state === "suspended") audioCtx.resume();

            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();

            osc.type = "sine";
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);

            gain.gain.setValueAtTime(0.15, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);

            osc.connect(gain);
            gain.connect(audioCtx.destination);

            osc.start();
            osc.stop(audioCtx.currentTime + duration);
        } catch (e) {}
    }

    // Button & Control Event Listeners
    btnToggleCamera.addEventListener("click", () => {
        if (isCameraRunning) stopCamera();
        else startCamera();
    });

    btnPlaceholderStart.addEventListener("click", startCamera);

    btnCalibrate.addEventListener("click", async () => {
        if (!isCameraRunning) {
            alert("Please start the Camera Guard first before saving baseline posture!");
            return;
        }
        if (lastDist > 0) {
            const val = Math.round(Math.max(35, Math.min(85, lastDist)));
            sliderSensitivity.value = val;
            valSensitivity.textContent = `${val} cm`;
            addLog(`Posture baseline saved: limit set to ${val}cm.`, "system");
            alert(`Ideal posture limit set to ${val}cm!`);

            if (mode === "python") {
                fetch("http://127.0.0.1:8000/api/calibrate", { method: "POST" }).catch(() => {});
            }
        }
    });

    function clearAirCanvas() {
        if (mode === "browser") browserDetector.clearAirCanvas();
        if (mode === "python") {
            fetch("http://127.0.0.1:8000/api/clear_canvas", { method: "POST" }).catch(() => {});
        }
        addLog("AIR CANVAS: Cleared!", "system");
    }

    if (btnClearCanvasTop) btnClearCanvasTop.addEventListener("click", clearAirCanvas);

    sliderSensitivity.addEventListener("input", (e) => {
        valSensitivity.textContent = `${e.target.value} cm`;
    });

    btnToggleSound.addEventListener("click", () => {
        audioEnabled = !audioEnabled;
        if (audioEnabled) {
            btnToggleSound.innerHTML = `<i class="fa-solid fa-volume-high"></i> Audio On`;
            addLog("Sound alerts enabled.", "system");
        } else {
            btnToggleSound.innerHTML = `<i class="fa-solid fa-volume-xmark"></i> Audio Off`;
            addLog("Sound alerts muted.", "system");
        }
    });

    btnResetDefaults.addEventListener("click", () => {
        sliderSensitivity.value = 55;
        valSensitivity.textContent = "55 cm";
        clearAirCanvas();
        addLog("Settings reset to defaults.", "system");
    });



    btnClearLog.addEventListener("click", () => {
        terminalLog.innerHTML = "";
        addLog("Log cleared.", "system");
    });

    // --- INTERACTIVE RISK CALCULATOR WIDGET LOGIC ---
    function updateRiskCalculator() {
        if (!calcHoursSlider) return;
        const hours = parseInt(calcHoursSlider.value, 10);
        calcHoursVal.textContent = `${hours} Hours`;

        const breakVal = parseInt(document.querySelector('input[name="breaks"]:checked')?.value || 30, 10);
        const screenVal = document.querySelector('input[name="screen"]:checked')?.value || "eye";

        let score = (hours * 7);
        if (breakVal === 60) score += 15;
        if (breakVal === 120) score += 30;
        if (screenVal === "laptop") score += 20;

        score = Math.min(100, Math.max(10, score));
        riskBarFill.style.width = `${score}%`;

        if (score < 40) {
            riskScoreText.textContent = "LOW RISK";
            riskScoreText.style.color = "#10B981";
            riskRecommendationText.textContent = `You spend ${hours} hours daily at your desk. Maintain your healthy ergonomics with baseline posture guard reminders!`;
        } else if (score < 70) {
            riskScoreText.textContent = "MODERATE RISK";
            riskScoreText.style.color = "#F59E0B";
            riskRecommendationText.textContent = `You spend ${hours} hours daily at your desk. Using AI Posture Guard will help reduce forward head posture by up to 75%.`;
        } else {
            riskScoreText.textContent = "HIGH SPINAL RISK";
            riskScoreText.style.color = "#EF4444";
            riskRecommendationText.textContent = `Warning: ${hours} hours daily without frequent breaks causes severe neck & eye fatigue. Turn on AI Posture Guard to prevent Tech Neck.`;
        }
    }

    if (calcHoursSlider) {
        calcHoursSlider.addEventListener("input", updateRiskCalculator);
        document.querySelectorAll('input[name="breaks"], input[name="screen"]').forEach(el => {
            el.addEventListener("change", updateRiskCalculator);
        });
        updateRiskCalculator();
    }

    // --- DISTANCE INFO MODAL LOGIC ---
    const btnDistInfo = document.getElementById("btn-dist-info");
    const modalDistInfo = document.getElementById("modal-dist-info");
    const btnCloseDistModal = document.getElementById("btn-close-dist-modal");
    const btnModalGotIt = document.getElementById("btn-modal-got-it");

    function openDistModal() {
        if (modalDistInfo) {
            modalDistInfo.classList.remove("hidden");
            addLog("Opened Eye Distance (cm) Info Window.", "system");
        }
    }

    function closeDistModal() {
        if (modalDistInfo) {
            modalDistInfo.classList.add("hidden");
        }
    }

    if (btnDistInfo) btnDistInfo.addEventListener("click", openDistModal);
    if (btnCloseDistModal) btnCloseDistModal.addEventListener("click", closeDistModal);
    if (btnModalGotIt) btnModalGotIt.addEventListener("click", closeDistModal);
    if (modalDistInfo) {
        modalDistInfo.addEventListener("click", (e) => {
            if (e.target === modalDistInfo) closeDistModal();
        });
    }

    function addLog(msg, type = "normal") {
        const timeStr = new Date().toLocaleTimeString();
        const entry = document.createElement("div");
        entry.className = `log-entry ${type}`;
        entry.innerHTML = `<span class="log-time">[${timeStr}]</span> ${msg}`;
        terminalLog.appendChild(entry);
        terminalLog.scrollTop = terminalLog.scrollHeight;
    }
});

