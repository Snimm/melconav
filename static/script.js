document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatHistory = document.getElementById('chat-history');
    const mapCanvas = document.getElementById('mapCanvas');
    const ctx = mapCanvas.getContext('2d');
    const locationSpan = document.getElementById('current-location');

    // Map State
    let mapScale = 50;
    let mapOffsetX = 0;
    let mapOffsetY = 0;
    let isDragging = false;
    let dragStartX = 0;
    let dragStartY = 0;

    // Map Event Listeners
    mapCanvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        const zoomIntensity = 0.1;
        const delta = e.deltaY > 0 ? -zoomIntensity : zoomIntensity;
        const newScale = mapScale + (mapScale * delta);

        // Limit zoom
        if (newScale > 5 && newScale < 500) {
            mapScale = newScale;
            // Redraw immediately if we have data, but we need the last data.
            // Since we don't persist data globally outside updateMap scope, 
            // the 1s interval will pick it up or we can store it.
            // Ideally, we move `updateMap` to use a stored state.
        }
    });

    mapCanvas.addEventListener('mousedown', (e) => {
        isDragging = true;
        dragStartX = e.clientX;
        dragStartY = e.clientY;
        mapCanvas.style.cursor = 'grabbing';
    });

    window.addEventListener('mousemove', (e) => {
        if (isDragging) {
            const dx = e.clientX - dragStartX;
            const dy = e.clientY - dragStartY;
            dragStartX = e.clientX;
            dragStartY = e.clientY;
            mapOffsetX += dx;
            mapOffsetY += dy;
        }
    });

    window.addEventListener('mouseup', () => {
        if (isDragging) {
            isDragging = false;
            mapCanvas.style.cursor = 'grab';
        }
    });

    // Store latest map data to allow redrawing on interaction
    let lastMapData = null;
    let lastUserLoc = null;

    // Poll for state every 1 second
    setInterval(fetchState, 1000);
    // Also re-draw loop or just redraw on event? 
    // Since fetchState is 1s, we should add a requestAnimationFrame loop 
    // or just call draw from event handlers if we want smooth 60fps pan/zoom.
    // For simplicity, let's just create a renderLoop or call draw from events.

    function render() {
        if (lastMapData) {
            updateMap(lastMapData, lastUserLoc);
        }
        requestAnimationFrame(render);
    }
    requestAnimationFrame(render);


    // Camera Source State
    let useExternalSource = false;
    let stream = null;
    let depthInterval = null;

    const camSource = document.getElementById('cam-source');
    const webcamVideo = document.getElementById('webcamVideo');
    const simVideo = document.getElementById('simVideo');

    const simDepth = document.getElementById('simDepth');
    const webcamDepth = document.getElementById('webcamDepth');

    const captureCanvas = document.getElementById('captureCanvas');

    function stopTracks() {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
        if (depthInterval) {
            clearInterval(depthInterval);
            depthInterval = null;
        }
    }

    function startDepthLoop() {
        if (depthInterval) clearInterval(depthInterval);

        depthInterval = setInterval(async () => {
            if (useExternalSource && webcamVideo.readyState === webcamVideo.HAVE_ENOUGH_DATA) {
                const ctx = captureCanvas.getContext('2d');
                captureCanvas.width = 320; // Downscale for speed? or keep original. Let's keep small for speed.
                captureCanvas.height = 240;
                ctx.drawImage(webcamVideo, 0, 0, captureCanvas.width, captureCanvas.height);
                const imageData = captureCanvas.toDataURL('image/jpeg', 0.7);

                try {
                    const response = await fetch('/calculate_depth', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ image: imageData })
                    });
                    const data = await response.json();
                    if (data.depth_image) {
                        webcamDepth.src = data.depth_image;
                    }
                } catch (e) {
                    console.error("Depth calculation failed:", e);
                }
            }
        }, 1000); // 1 FPS as requested
    }

    function setMapEnabled(enabled) {
        const mapCard = document.querySelector('.map-card');
        if (mapCard) {
            if (enabled) {
                mapCard.style.opacity = '1';
                mapCard.style.pointerEvents = 'auto';
                const title = mapCard.querySelector('h2');
                if (title) title.textContent = "Live Map";
            } else {
                mapCard.style.opacity = '0.5';
                mapCard.style.pointerEvents = 'none';
                const title = mapCard.querySelector('h2');
                if (title) title.textContent = "Live Map (Disabled)";
            }
        }
    }

    if (camSource) {
        camSource.addEventListener('change', async (e) => {
            const mode = e.target.value;
            stopTracks();

            if (mode === 'simulator') {
                useExternalSource = false;
                webcamVideo.style.display = 'none';
                simVideo.style.display = 'block';

                // Show Sim Depth
                if (simDepth) simDepth.style.display = 'block';
                if (webcamDepth) webcamDepth.style.display = 'none';

                setMapEnabled(true);
            } else {
                useExternalSource = true;
                setMapEnabled(false);

                // Show Webcam Depth
                if (simDepth) simDepth.style.display = 'none';
                if (webcamDepth) webcamDepth.style.display = 'block';

                try {
                    if (mode === 'webcam') {
                        stream = await navigator.mediaDevices.getUserMedia({ video: true });
                    } else if (mode === 'screen') {
                        stream = await navigator.mediaDevices.getDisplayMedia({ video: true });
                    }

                    webcamVideo.srcObject = stream;
                    webcamVideo.style.display = 'block';
                    simVideo.style.display = 'none';

                    // Start Depth Injection
                    startDepthLoop();

                } catch (err) {
                    console.error(`Error accessing ${mode}:`, err);
                    alert(`Could not access ${mode}. Please check permissions.`);
                    // Revert to simulator
                    camSource.value = 'simulator';
                    useExternalSource = false;
                    webcamVideo.style.display = 'none';
                    simVideo.style.display = 'block';
                    if (simDepth) simDepth.style.display = 'block';
                    if (webcamDepth) webcamDepth.style.display = 'none';
                    setMapEnabled(true);
                }
            }
        });
    }

    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const query = userInput.value.trim();
        if (!query) return;

        // Add user message to UI immediately
        appendMessage('user', query);
        userInput.value = '';

        // Capture image if using external source
        let imageData = null;
        if (useExternalSource && webcamVideo.readyState === webcamVideo.HAVE_ENOUGH_DATA) {
            const ctx = captureCanvas.getContext('2d');
            captureCanvas.width = webcamVideo.videoWidth;
            captureCanvas.height = webcamVideo.videoHeight;
            ctx.drawImage(webcamVideo, 0, 0, captureCanvas.width, captureCanvas.height);
            imageData = captureCanvas.toDataURL('image/jpeg');
        }

        // Show loading indicator
        const loadingId = appendLoading();
        setGenerating(true); // Show stop button

        try {
            const payload = { query: query };
            if (imageData) {
                payload.image = imageData;
            }

            const response = await fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            // Remove loading indicator
            removeLoading(loadingId);
            setGenerating(false); // Hide stop button

            const data = await response.json();

            if (data.error) {
                appendMessage('guide', `Error: ${data.error}`);
            } else {
                if (data.aborted) {
                    appendMessage('guide', '[Aborted]');
                } else {
                    // appendMessage('guide', data.response); // Removed to prevent duplication
                    // Fetch state immediately to sync chat history (including the new response)
                    await fetchState();

                    // Optionally play audio if provided
                    if (data.audio_url) {
                        const audio = new Audio(data.audio_url);
                        audio.play().catch(e => console.log("Audio play failed (interaction needed?):", e));
                    }
                }
            }
        } catch (err) {
            removeLoading(loadingId);
            setGenerating(false);
            appendMessage('guide', 'Error communicating with server.');
            console.error(err);
        }
    });

    // Add Next Image Button Handler
    const nextBtn = document.getElementById('next-image-btn');
    if (nextBtn) {
        nextBtn.addEventListener('click', async () => {
            try {
                const res = await fetch('/next_image', { method: 'POST' });
                const data = await res.json();
                console.log("Switched to next image:", data);
                if (data.map && data.user_location) {
                    // updateMap(data.map, data.user_location); // let render loop handle it
                    lastMapData = data.map;
                    lastUserLoc = data.user_location;
                }
            } catch (err) {
                console.error("Error switching next image:", err);
            }
        });
    }

    // Add Prev Image Button Handler
    const prevBtn = document.getElementById('prev-image-btn');
    if (prevBtn) {
        prevBtn.addEventListener('click', async () => {
            try {
                const res = await fetch('/prev_image', { method: 'POST' });
                const data = await res.json();
                console.log("Switched to prev image:", data);
                if (data.map && data.user_location) {
                    // updateMap(data.map, data.user_location); // let render loop handle it
                    lastMapData = data.map;
                    lastUserLoc = data.user_location;
                }
            } catch (err) {
                console.error("Error switching prev image:", err);
            }
        });
    }

    // --- Chat Controls (Stop, Reset, Undo) ---
    const stopBtn = document.getElementById('stop-btn');
    const sendBtn = document.getElementById('send-btn');
    const resetBtn = document.getElementById('reset-btn');
    const undoBtn = document.getElementById('undo-btn');

    let isGenerating = false;

    function setGenerating(generating) {
        isGenerating = generating;
        if (generating) {
            if (sendBtn) sendBtn.style.display = 'none';
            if (stopBtn) stopBtn.style.display = 'block';
        } else {
            if (sendBtn) sendBtn.style.display = 'block';
            if (stopBtn) stopBtn.style.display = 'none';
        }
    }

    if (stopBtn) {
        stopBtn.addEventListener('click', async () => {
            console.log("Stop requested");
            try {
                await fetch('/stop', { method: 'POST' });
                // UI update will happen when response returns or we manually force it
                // But typically we wait for the loop to break. 
                // We can force the state back now.
                setGenerating(false);
                const loadingEl = document.querySelector('.loading-bubble');
                if (loadingEl) {
                    const msgDiv = loadingEl.closest('.message');
                    if (msgDiv) msgDiv.remove();
                }
                appendMessage('guide', '[Stopped by user]');
            } catch (e) {
                console.error("Error stopping:", e);
            }
        });
    }

    if (resetBtn) {
        resetBtn.addEventListener('click', async () => {
            if (!confirm("Are you sure you want to reset the conversation?")) return;
            try {
                await fetch('/reset_chat', { method: 'POST' });
                // Clear UI
                chatHistory.innerHTML = '';
                const sysMsg = document.createElement('div');
                sysMsg.className = 'message guide-message';
                sysMsg.innerHTML = '<div class="bubble">System ready. Waiting for query...</div>';
                chatHistory.appendChild(sysMsg);
                renderedMessageCount = 0; // Reset counter
            } catch (e) {
                console.error("Error resetting:", e);
            }
        });
    }

    if (undoBtn) {
        undoBtn.addEventListener('click', async () => {
            try {
                const res = await fetch('/undo_chat', { method: 'POST' });
                const data = await res.json();
                if (data.status === 'undone') {
                    // We can either reload the whole history or just remove the last elements.
                    // Reloading is safer to sync with backend.
                    // But we have fetchState loop running every 1s.
                    // Let's rely on fetchState or force clear and fetch?

                    // To see immediate effect without flickering:
                    // 1. Remove last user msg and last guide msg from DOM.
                    // 2. Fetch state will eventually sync.

                    // Let's just trigger a fetchState immediate.
                    // But first, let's remove ALL logic and let fetchState rebuild? 
                    // Or smart remove.

                    // Simplest: Remove everything and let fetchState repopulate (might flicker).
                    // Better: iterate backwards and remove.

                    // Since `fetchState` only appends new messages, we need it to support *removing* messages if history shrank.
                    // Our `fetchState` logic specifically says: 
                    // "if (data.chat_history && data.chat_history.length > renderedMessageCount)" 
                    // It handles GROWING. It does NOT handle SHRINKING.
                    // We must update `fetchState` to handle full sync or handle shrinking.

                    // QUICK FIX: Clear Chat UI relative to history length?
                    // Let's just reload page? No that's bad.
                    // Let's clear chatHistory DOM and reset renderedMessageCount to 0, 
                    // then call fetchState.
                    chatHistory.innerHTML = '';
                    renderedMessageCount = 0;
                    await fetchState();
                }
            } catch (e) {
                console.error("Error undoing:", e);
            }
        });
    }

    // --- Voice Recognition Logic ---
    const micBtn = document.getElementById('mic-btn');
    if (micBtn) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = true; // CHANGED: True to keep listening while held
            recognition.lang = 'en-US';
            recognition.interimResults = false;

            let shouldBeRecording = false;
            let isActualRecording = false;

            const startListening = () => {
                shouldBeRecording = true;
                micBtn.classList.add('recording');

                if (!isActualRecording) {
                    try {
                        recognition.start();
                    } catch (e) {
                        console.error("Start error:", e);
                    }
                }
            };

            micBtn.addEventListener('click', (e) => {
                e.preventDefault();
                if (shouldBeRecording) {
                    // Turn OFF
                    shouldBeRecording = false;
                    micBtn.classList.remove('recording');
                    try { recognition.stop(); } catch (e) { }
                } else {
                    // Turn ON
                    startListening();
                }
            });

            // Keyboard Support (Spacebar Toggle)
            window.addEventListener('keydown', (e) => {
                if (e.code === 'Space' && !e.repeat) {
                    // Don't trigger if user is typing in the input box
                    if (document.activeElement === userInput) return;

                    e.preventDefault(); // Prevent scrolling

                    if (shouldBeRecording) {
                        shouldBeRecording = false;
                        micBtn.classList.remove('recording');
                        try { recognition.stop(); } catch (e) { }
                    } else {
                        startListening();
                    }
                }
            });
            // Remove old keyup listener as we are toggling on keydown

            // Remove old hold listeners
            // (These are replaced by the 'click' listener above)

            recognition.onstart = () => {
                isActualRecording = true;
                console.log("Voice: Started");
            };

            recognition.onend = () => {
                isActualRecording = false;
                console.log("Voice: Ended");

                if (shouldBeRecording) {
                    console.log("Voice: Restarting (hold)...");
                    // Add delay to allow browser to clear state
                    setTimeout(() => {
                        if (shouldBeRecording && !isActualRecording) {
                            try {
                                recognition.start();
                            } catch (e) {
                                console.error("Restart error:", e);
                                // If fail, try one more time? Or just give up visually
                                micBtn.classList.remove('recording');
                                shouldBeRecording = false;
                            }
                        }
                    }, 50);
                } else {
                    micBtn.classList.remove('recording');
                }
            };

            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                userInput.value = transcript;
                // Optional: Auto-submit on voice match? 
                // Let's assume user wants to review, or just focus for them.
                userInput.focus();
                // If you want to auto send:
                // chatForm.dispatchEvent(new Event('submit')); 
            };

            recognition.onerror = (event) => {
                console.error("Speech recognition error", event.error);
                isActualRecording = false;

                // If 'no-speech', we generally want to just restart (handled by onend)
                // If 'not-allowed' or 'service-not-allowed', we must stop.
                if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
                    shouldBeRecording = false;
                    micBtn.classList.remove('recording');
                }
                // For other errors, we leave 'shouldBeRecording' as true, 
                // so onend will try to restart.
            }

        } else {
            console.log("Web Speech API not supported in this browser.");
            micBtn.style.display = 'none'; // Hide if not supported
        }
    }

    function appendLoading() {
        const msgDiv = document.createElement('div');
        const id = 'loading-' + Date.now();
        msgDiv.id = id;
        msgDiv.className = 'message guide-message';

        const bubble = document.createElement('div');
        msgDiv.className = 'bubble loading-bubble';

        // Add loading dots
        for (let i = 0; i < 3; i++) {
            const dot = document.createElement('div');
            dot.className = 'dot';
            bubble.appendChild(dot);
        }

        msgDiv.appendChild(bubble);
        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
        return id;
    }

    function removeLoading(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    function appendMessage(sender, text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}-message`;

        const bubble = document.createElement('div');
        bubble.className = 'bubble';

        // Handle Icons
        if (text && text.includes("[ICON:PHONE]")) {
            const iconHtml = '<span class="icon" style="font-size: 1.2rem; margin-right: 5px;">📞</span>';
            bubble.innerHTML = text.replace("[ICON:PHONE]", iconHtml);
        } else {
            bubble.textContent = text;
        }

        msgDiv.appendChild(bubble);

        // Add TTS Button for guide messages
        if (sender === 'guide') {
            const ttsBtn = document.createElement('button');
            ttsBtn.className = 'tts-btn';
            ttsBtn.title = "Read aloud";
            ttsBtn.type = "button"; // Prevent form submission if inside form
            ttsBtn.innerHTML = `
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                    <path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                </svg>
            `;
            ttsBtn.onclick = (e) => {
                e.stopPropagation(); // Prevent bubbling
                window.speechSynthesis.cancel(); // Stop current speech
                const textToSpeak = bubble.textContent;
                const utterance = new SpeechSynthesisUtterance(textToSpeak);
                window.speechSynthesis.speak(utterance);
            };
            msgDiv.appendChild(ttsBtn);
        }

        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // Track how many messages we have shown
    let renderedMessageCount = 0;

    async function fetchState() {
        try {
            const res = await fetch('/state');
            const data = await res.json();

            // console.log('fetchState data:', data);

            if (data.map && data.user_location) {
                lastMapData = data.map;
                lastUserLoc = data.user_location;
            }

            const macroEl = document.getElementById('nav-macro');
            const microEl = document.getElementById('nav-micro');

            if (macroEl) {
                macroEl.textContent = data.nav_macro || "No active plan.";
            }

            if (microEl) {
                microEl.textContent = data.nav_micro || "---";
            }

            // Sync chat history
            if (data.chat_history && data.chat_history.length > renderedMessageCount) {
                // Determine which messages are new
                const newMessages = data.chat_history.slice(renderedMessageCount);
                newMessages.forEach(msg => {
                    // Check if this message is already shown (last child) to prevent duplication
                    // from optimistic updates or form submissions.
                    // Get all message elements and filter out loading indicators to find the true last message
                    const messages = Array.from(chatHistory.children).filter(el => !el.id || !el.id.startsWith('loading-'));
                    const lastMsg = messages.length > 0 ? messages[messages.length - 1] : null;
                    const lastText = lastMsg ? lastMsg.innerText.trim() : "";

                    // Simple text match check. (Sender check would be better but DOM structure is complex)
                    // The bubble contains the text.
                    if (lastMsg) {
                        // lastMsg is div.message -> div.bubble
                        const bubble = lastMsg.querySelector('.bubble');
                        if (bubble && bubble.textContent.trim() === msg.text.trim()) {
                            // Already shown, skip.
                            return;
                        }
                    }

                    appendMessage(msg.sender, msg.text);
                });
                renderedMessageCount = data.chat_history.length;
            }

        } catch (err) {
            console.error("Error fetching state:", err);
        }
    }




    function updateMap(mapData, userLoc) {
        // Clear canvas
        ctx.clearRect(0, 0, mapCanvas.width, mapCanvas.height);

        if (!mapData || !mapData.nodes) return;

        const edges = mapData.edges;

        const centerX = mapCanvas.width / 2;
        const centerY = mapCanvas.height / 2;

        // Use global variables
        const scale = mapScale;
        const offX = mapOffsetX;
        const offY = mapOffsetY;

        // Helper to transform coordinates
        const toScreen = (x, y) => {
            return {
                x: centerX + (x * scale) + offX,
                y: centerY - (y * scale) + offY // Invert Y
            };
        };

        // Draw edges
        ctx.strokeStyle = '#555';
        ctx.lineWidth = 2;

        if (edges) {
            edges.forEach(edge => {
                const [u, v] = edge;

                const start = toScreen(u[0], u[1]);
                const end = toScreen(v[0], v[1]);

                ctx.beginPath();
                ctx.moveTo(start.x, start.y);
                ctx.lineTo(end.x, end.y);
                ctx.stroke();
            });
        }

        // Draw nodes
        for (const [key, name] of Object.entries(mapData.nodes)) {
            const parts = key.replace(/[()]/g, '').split(',');
            const x = parseInt(parts[0]);
            const y = parseInt(parts[1]);

            if (isNaN(x) || isNaN(y)) continue;

            const pos = toScreen(x, y);

            // Draw Node
            ctx.fillStyle = '#888';
            ctx.beginPath();
            ctx.arc(pos.x, pos.y, 6, 0, Math.PI * 2);
            ctx.fill();

            // Draw Label
            ctx.fillStyle = '#aaa';
            ctx.font = '12px Inter';
            ctx.fillText(name, pos.x + 10, pos.y + 3);
        }

        // Draw User
        if (userLoc) {
            const ux = userLoc[0];
            const uy = userLoc[1];
            const uPos = toScreen(ux, uy);

            ctx.fillStyle = '#3b82f6'; // Blue
            ctx.beginPath();
            ctx.arc(uPos.x, uPos.y, 8, 0, Math.PI * 2);
            ctx.fill();

            // Update Text (Find name logic is same, but we can do it here or outside)
            let locName = "Unknown";
            for (const [key, name] of Object.entries(mapData.nodes)) {
                const parts = key.replace(/[()]/g, '').split(',');
                if (parseInt(parts[0]) === ux && parseInt(parts[1]) === uy) {
                    locName = name;
                    break;
                }
            }
            if (locationSpan) locationSpan.textContent = locName;
        }
    }
});
