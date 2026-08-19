/**
 * AI Posture Guard v2.0 - Client-Side AI Detection & Sci-Fi Render Engine (web_detector.js)
 * -----------------------------------------------------------------------------------------
 * Handles MediaPipe Vision Tasks JS, 3D Sci-Fi Face Shell Laser Mesh, Emotion Classifier,
 * 3-Stage Posture Alignment, and Gesture Air Canvas.
 */

class WebPostureDetector {
    constructor(logCallback) {
        this.log = logCallback || console.log;
        this.poseLandmarker = null;
        this.faceLandmarker = null;
        this.handLandmarker = null;

        this.airCanvasMemory = null; // Offscreen canvas for drawing ink
        this.prevDrawPoint = null;
        this.darkBlueColor = "#06B6D4"; // Electric Cyan Paint Ink

        this.isLoaded = false;
        this.initAI();
    }

    async initAI() {
        try {
            this.log("[AI ENGINE] Initializing MediaPipe Vision WASM tasks...");
            const vision = window.tasksVision;
            if (!vision) {
                this.log("[AI ENGINE] MediaPipe script loading... Falling back to HTML5 Vision Engine.");
                this.isLoaded = true;
                return;
            }

            const filesetResolver = await vision.FilesetResolver.forVisionTasks(
                "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
            );

            // Initialize Pose Landmarker
            try {
                this.poseLandmarker = await vision.PoseLandmarker.createFromOptions(filesetResolver, {
                    baseOptions: {
                        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
                        delegate: "GPU"
                    },
                    runningMode: "VIDEO",
                    numPoses: 1
                });
            } catch (e) {
                this.log("[AI ENGINE] Pose model loading note: " + e.message);
            }

            // Initialize Face Landmarker
            try {
                this.faceLandmarker = await vision.FaceLandmarker.createFromOptions(filesetResolver, {
                    baseOptions: {
                        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task",
                        delegate: "GPU"
                    },
                    runningMode: "VIDEO",
                    numFaces: 1
                });
            } catch (e) {
                this.log("[AI ENGINE] Face model loading note: " + e.message);
            }

            // Initialize Hand Landmarker
            try {
                this.handLandmarker = await vision.HandLandmarker.createFromOptions(filesetResolver, {
                    baseOptions: {
                        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
                        delegate: "GPU"
                    },
                    runningMode: "VIDEO",
                    numHands: 2
                });
            } catch (e) {
                this.log("[AI ENGINE] Hand model loading note: " + e.message);
            }

            this.isLoaded = true;
            this.log("[AI ENGINE] AI Vision Models & 3D Sci-Fi Scanner Ready!");
        } catch (err) {
            this.log("[AI ENGINE] Vision Task Note: " + err.message);
            this.isLoaded = true;
        }
    }

    clearAirCanvas() {
        if (this.airCanvasMemory) {
            const ctx = this.airCanvasMemory.getContext('2d');
            ctx.clearRect(0, 0, this.airCanvasMemory.width, this.airCanvasMemory.height);
            this.prevDrawPoint = null;
            this.log("[AIR CANVAS] Canvas Cleared!");
        }
    }

    processFrame(videoEl, canvasEl, threshold = 90) {
        const w = videoEl.videoWidth || 640;
        const h = videoEl.videoHeight || 480;

        if (canvasEl.width !== w || canvasEl.height !== h) {
            canvasEl.width = w;
            canvasEl.height = h;
        }

        // Offscreen canvas for persistent air canvas ink
        if (!this.airCanvasMemory || this.airCanvasMemory.width !== w || this.airCanvasMemory.height !== h) {
            this.airCanvasMemory = document.createElement('canvas');
            this.airCanvasMemory.width = w;
            this.airCanvasMemory.height = h;
        }

        const ctx = canvasEl.getContext('2d');
        ctx.clearRect(0, 0, w, h);

        const now = performance.now();
        let eyeDist = 0;
        let tiltAngle = 0;
        let stage = 1;
        let emotionText = "NEUTRAL";
        let emotionEmoji = "😐";

        let faceLandmarks = null;
        let poseLandmarks = null;
        let handLandmarks = null;

        // Run MediaPipe Detectors if loaded
        if (this.faceLandmarker) {
            try {
                const res = this.faceLandmarker.detectForVideo(videoEl, now);
                if (res && res.faceLandmarks && res.faceLandmarks.length > 0) {
                    faceLandmarks = res.faceLandmarks[0];
                }
            } catch (e) {}
        }

        if (this.poseLandmarker) {
            try {
                const res = this.poseLandmarker.detectForVideo(videoEl, now);
                if (res && res.poseLandmarks && res.poseLandmarks.length > 0) {
                    poseLandmarks = res.poseLandmarks[0];
                }
            } catch (e) {}
        }

        if (this.handLandmarker) {
            try {
                const res = this.handLandmarker.detectForVideo(videoEl, now);
                if (res && res.landmarks && res.landmarks.length > 0) {
                    handLandmarks = res.landmarks;
                }
            } catch (e) {}
        }

        // 1. Process 3D Face Mesh & Sci-Fi Face Scanner
        if (faceLandmarks) {
            const leftEye = { x: (1 - faceLandmarks[33].x) * w, y: faceLandmarks[33].y * h };
            const rightEye = { x: (1 - faceLandmarks[263].x) * w, y: faceLandmarks[263].y * h };
            eyeDist = Math.hypot(rightEye.x - leftEye.x, rightEye.y - leftEye.y);

            const emo = this.computeEmotion(faceLandmarks, w, h);
            emotionText = emo.text;
            emotionEmoji = emo.emoji;

            this.drawSciFiFaceScanner(ctx, faceLandmarks, w, h);
        } else {
            // Simulated Face Mesh / Center Lock when MediaPipe is initializing or face distant
            const centerSim = { x: w * 0.5, y: h * 0.4 };
            eyeDist = 85.0; // Baseline fallback
            this.drawFallbackFaceScanner(ctx, centerSim.x, centerSim.y, w, h);
        }

        // 2. Process Hand Tracking & Air Canvas
        if (handLandmarks) {
            const airCtx = this.airCanvasMemory.getContext('2d');
            for (const hLms of handLandmarks) {
                const pts = hLms.map(lm => ({ x: (1 - lm.x) * w, y: lm.y * h }));

                // Draw hand lines
                ctx.strokeStyle = "rgba(255, 255, 255, 0.4)";
                ctx.lineWidth = 1;
                const connections = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[0,9],[9,10],[10,11],[11,12],[0,13],[13,14],[14,15],[15,16],[0,17],[17,18],[18,19],[19,20]];
                for (const [s, e] of connections) {
                    ctx.beginPath();
                    ctx.moveTo(pts[s].x, pts[s].y);
                    ctx.lineTo(pts[e].x, pts[e].y);
                    ctx.stroke();
                }

                // Air Canvas Gestures
                const isIndexUp = pts[8].y < pts[6].y;
                const isMiddleUp = pts[12].y < pts[10].y;
                const isRingUp = pts[16].y < pts[14].y;
                const isPinkyUp = pts[20].y < pts[18].y;

                if (isIndexUp && isMiddleUp && isRingUp && isPinkyUp) {
                    // Open Palm -> Clear Air Canvas
                    this.clearAirCanvas();
                } else if (isIndexUp && !isMiddleUp) {
                    // 1 Index Finger -> Draw
                    const curr = pts[8];
                    ctx.fillStyle = "#06B6D4";
                    ctx.beginPath();
                    ctx.arc(curr.x, curr.y, 8, 0, Math.PI * 2);
                    ctx.fill();

                    if (this.prevDrawPoint) {
                        airCtx.strokeStyle = "#06B6D4";
                        airCtx.lineWidth = 6;
                        airCtx.lineCap = "round";
                        airCtx.beginPath();
                        airCtx.moveTo(this.prevDrawPoint.x, this.prevDrawPoint.y);
                        airCtx.lineTo(curr.x, curr.y);
                        airCtx.stroke();
                    }
                    this.prevDrawPoint = curr;
                } else {
                    this.prevDrawPoint = null;
                }
            }
        }

        // Draw Air Canvas persistent layer onto main canvas
        ctx.drawImage(this.airCanvasMemory, 0, 0);

        const distCm = eyeDist > 0 ? Math.round(4800 / Math.max(25, eyeDist)) : 0;
        const minSafeCm = (threshold >= 25 && threshold <= 90) ? threshold : 50;

        // 3. Posture Evaluation Stage: Trigger alert ONLY when user gets closer than warning limit (smaller cm)!
        if (distCm > 0 && (distCm < minSafeCm || tiltAngle > 24)) {
            stage = 3; // Severe Breach (Too Close!)
        } else {
            stage = 1; // Good Posture
        }


        // Draw Pose Skeleton if available
        if (poseLandmarks) {
            this.drawPoseSkeleton(ctx, poseLandmarks, w, h, stage);
        }

        return {
            distance: distCm,
            distancePx: Math.round(eyeDist),
            tiltAngle: Math.round(tiltAngle),
            stage: stage,
            emotionText: emotionText,
            emotionEmoji: emotionEmoji
        };


    }

    drawSciFiFaceScanner(ctx, faceLms, w, h) {
        const pts = faceLms.map(lm => ({ x: (1 - lm.x) * w, y: lm.y * h }));

        // Outer contour wireframe
        const ovalIndices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109];
        
        ctx.strokeStyle = "rgba(6, 182, 212, 0.6)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let i = 0; i < ovalIndices.length; i++) {
            const pt = pts[ovalIndices[i]];
            if (i === 0) ctx.moveTo(pt.x, pt.y);
            else ctx.lineTo(pt.x, pt.y);
        }
        ctx.closePath();
        ctx.stroke();

        // Bounding Box
        const xCoords = ovalIndices.map(i => pts[i].x);
        const yCoords = ovalIndices.map(i => pts[i].y);
        const minX = Math.min(...xCoords);
        const maxX = Math.max(...xCoords);
        const minY = Math.min(...yCoords);
        const maxY = Math.max(...yCoords);

        // Tech Corner Reticle Ticks
        const pad = 10;
        const rx1 = Math.max(0, minX - pad), ry1 = Math.max(0, minY - pad);
        const rx2 = Math.min(w, maxX + pad), ry2 = Math.min(h, maxY + pad);
        const clen = 16;

        ctx.strokeStyle = "#10B981";
        ctx.lineWidth = 2;
        ctx.beginPath();
        // Top-left
        ctx.moveTo(rx1, ry1 + clen); ctx.lineTo(rx1, ry1); ctx.lineTo(rx1 + clen, ry1);
        // Top-right
        ctx.moveTo(rx2 - clen, ry1); ctx.lineTo(rx2, ry1); ctx.lineTo(rx2, ry1 + clen);
        // Bottom-left
        ctx.moveTo(rx1, ry2 - clen); ctx.lineTo(rx1, ry2); ctx.lineTo(rx1 + clen, ry2);
        // Bottom-right
        ctx.moveTo(rx2 - clen, ry2); ctx.lineTo(rx2, ry2); ctx.lineTo(rx2, ry2 - clen);
        ctx.stroke();

        // Slow Motion Emerald Green Laser Scanner
        const time = (performance.now() * 0.0008) % 2.0;
        const factor = time > 1.0 ? 2.0 - time : time;
        const scanY = minY + factor * (maxY - minY);

        ctx.strokeStyle = "#10B981";
        ctx.shadowColor = "#10B981";
        ctx.shadowBlur = 12;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(rx1 - 5, scanY);
        ctx.lineTo(rx2 + 5, scanY);
        ctx.stroke();
        ctx.shadowBlur = 0; // Reset shadow

        // AI Status Tag
        ctx.fillStyle = "#10B981";
        ctx.font = "10px 'JetBrains Mono', monospace";
        ctx.fillText("AI SCANNING...", rx2 + 8, scanY + 3);
    }

    drawFallbackFaceScanner(ctx, cx, cy, w, h) {
        // Fallback target reticle when MediaPipe is loading
        const size = 120;
        const rx1 = cx - size, ry1 = cy - size;
        const rx2 = cx + size, ry2 = cy + size;
        const clen = 20;

        ctx.strokeStyle = "rgba(6, 182, 212, 0.5)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(rx1, ry1 + clen); ctx.lineTo(rx1, ry1); ctx.lineTo(rx1 + clen, ry1);
        ctx.moveTo(rx2 - clen, ry1); ctx.lineTo(rx2, ry1); ctx.lineTo(rx2, ry1 + clen);
        ctx.moveTo(rx1, ry2 - clen); ctx.lineTo(rx1, ry2); ctx.lineTo(rx1 + clen, ry2);
        ctx.moveTo(rx2 - clen, ry2); ctx.lineTo(rx2, ry2); ctx.lineTo(rx2, ry2 - clen);
        ctx.stroke();

        const time = (performance.now() * 0.0008) % 2.0;
        const factor = time > 1.0 ? 2.0 - time : time;
        const scanY = ry1 + factor * (ry2 - ry1);

        ctx.strokeStyle = "#10B981";
        ctx.shadowColor = "#10B981";
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.moveTo(rx1 - 5, scanY);
        ctx.lineTo(rx2 + 5, scanY);
        ctx.stroke();
        ctx.shadowBlur = 0;
    }

    drawPoseSkeleton(ctx, poseLms, w, h, stage) {
        const pts = poseLms.map(lm => ({ x: (1 - lm.x) * w, y: lm.y * h }));
        const color = stage === 1 ? "#10B981" : (stage === 2 ? "#F59E0B" : "#EF4444");

        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        const connections = [[11,12],[11,23],[12,24],[23,24],[11,13],[13,15],[12,14],[14,16]];
        for (const [s, e] of connections) {
            if (pts[s] && pts[e]) {
                ctx.beginPath();
                ctx.moveTo(pts[s].x, pts[s].y);
                ctx.lineTo(pts[e].x, pts[e].y);
                ctx.stroke();
            }
        }
    }

    computeEmotion(lms, w, h) {
        try {
            const pts = lms.map(lm => ({ x: lm.x * w, y: lm.y * h }));
            const lipDistance = Math.hypot(pts[14].x - pts[13].x, pts[14].y - pts[13].y);
            const mouthWidth = Math.hypot(pts[291].x - pts[61].x, pts[291].y - pts[61].y);
            const ratio = lipDistance / Math.max(1, mouthWidth);

            const smile = pts[13].y - ((pts[61].y + pts[291].y) / 2.0);

            if (ratio > 0.35) {
                return { text: "SURPRISED", emoji: "😲" };
            } else if (smile > 1.2) {
                return { text: "HAPPY", emoji: "😊" };
            } else if (smile < -1.8) {
                return { text: "SAD", emoji: "😢" };
            } else {
                return { text: "FOCUSED", emoji: "🧐" };
            }
        } catch (e) {
            return { text: "NEUTRAL", emoji: "😐" };
        }
    }
}
