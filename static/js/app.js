document.addEventListener('DOMContentLoaded', () => {
    // Instantiate Diagram and Evaluator
    const diagram = new ArchitectureDiagram('flowchart-canvas');
    const evaluatorUI = new EvaluatorUI();

    // DOM Elements
    const queryInput = document.getElementById('query-input');
    const routeBtn = document.getElementById('route-btn');
    const presetChips = document.querySelectorAll('.preset-chip');
    
    const thresholdSlider = document.getElementById('threshold-slider');
    const thresholdVal = document.getElementById('threshold-val');

    // Output Elements
    const langBadge = document.getElementById('lang-badge');
    const codeMixBadge = document.getElementById('code-mix-badge');
    const confidenceBadge = document.getElementById('confidence-badge');
    const probContainer = document.getElementById('prob-container');
    const routeBanner = document.getElementById('route-banner');
    const routeTitle = document.getElementById('route-title');
    const routeDesc = document.getElementById('route-desc');
    const clarificationBox = document.getElementById('clarification-box');
    const clarificationText = document.getElementById('clarification-text');
    const jsonOutput = document.getElementById('json-output');

    // System Status
    const statusDot = document.getElementById('status-dot');
    const statusText = document.getElementById('status-text');

    // Tab Navigation
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            const targetId = btn.getAttribute('data-tab');
            document.getElementById(targetId).classList.add('active');

            if (targetId === 'sandbox') {
                diagram.resize();
            }
        });
    });

    // Preset Chips Handler
    presetChips.forEach(chip => {
        chip.addEventListener('click', () => {
            const prompt = chip.getAttribute('data-prompt');
            if (prompt) {
                queryInput.value = prompt;
                handleRouting();
            }
        });
    });

    // Threshold Slider
    if (thresholdSlider) {
        thresholdSlider.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            if (thresholdVal) thresholdVal.innerText = `${Math.round(val * 100)}%`;
            updateServerConfig({ threshold: val });
        });
    }

    // Submit Routing
    if (routeBtn) {
        routeBtn.addEventListener('click', () => handleRouting());
    }

    queryInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
            handleRouting();
        }
    });

    async function handleRouting() {
        const text = queryInput.value.trim();
        if (!text) return;

        routeBtn.disabled = true;
        routeBtn.innerHTML = '<span>⚡</span> Evaluating Model...';

        const threshold = thresholdSlider ? parseFloat(thresholdSlider.value) : 0.85;

        try {
            const resp = await fetch('/api/route', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text, threshold })
            });

            if (!resp.ok) throw new Error('Failed to compute route');
            const data = await resp.json();
            renderDecision(data);
        } catch (err) {
            console.error(err);
            alert('Routing error: ' + err.message);
        } finally {
            routeBtn.disabled = false;
            routeBtn.innerHTML = '<span>🎯</span> Evaluate & Route Query';
        }
    }

    function renderDecision(data) {
        // 1. Language & Badges
        if (langBadge) langBadge.innerText = `Language: ${data.detected_language}`;
        if (codeMixBadge) {
            if (data.is_code_mixed) {
                codeMixBadge.style.display = 'inline-block';
                codeMixBadge.innerText = `Code-Mixed: ${data.code_mix_details || 'Yes'}`;
            } else {
                codeMixBadge.style.display = 'none';
            }
        }
        if (confidenceBadge) {
            confidenceBadge.innerText = `Confidence: ${Math.round(data.confidence * 100)}%`;
        }

        // 2. Probabilities Bars
        if (probContainer) {
            probContainer.innerHTML = '';
            const sorted = Object.entries(data.probabilities).sort((a, b) => b[1] - a[1]);

            sorted.forEach(([cat, prob], idx) => {
                const percent = Math.round(prob * 100);
                const isTop = idx === 0;

                const itemHtml = `
                    <div class="prob-item ${isTop ? 'top' : ''}">
                        <div class="prob-header">
                            <span>${isTop ? '🏆 ' : ''}${cat}</span>
                            <span>${percent}%</span>
                        </div>
                        <div class="prob-track">
                            <div class="prob-fill" style="width: ${percent}%;"></div>
                        </div>
                    </div>
                `;
                probContainer.insertAdjacentHTML('beforeend', itemHtml);
            });
        }

        // 3. Route Banner
        if (routeBanner) {
            if (data.action === 'AUTO_ROUTE') {
                routeBanner.className = 'route-banner auto';
                routeTitle.innerText = `✓ Confidence (${Math.round(data.confidence * 100)}%) ≥ Threshold (${Math.round(data.threshold_used * 100)}%)`;
                routeDesc.innerText = `→ Automated Route: ${data.destination_workflow}`;
                if (clarificationBox) clarificationBox.style.display = 'none';
            } else {
                routeBanner.className = 'route-banner clarification';
                routeTitle.innerText = `⚠️ Confidence (${Math.round(data.confidence * 100)}%) < Threshold (${Math.round(data.threshold_used * 100)}%)`;
                routeDesc.innerText = `→ Escalated to LLM Clarification Workflow`;
                
                if (clarificationBox && data.clarification_question) {
                    clarificationBox.style.display = 'block';
                    clarificationText.innerText = data.clarification_question;
                }
            }
        }

        // 4. Update Canvas Architecture Diagram
        diagram.setRouteState(data.action, data.top_category, data.confidence, data.threshold_used);

        // 5. JSON Raw Payload
        if (jsonOutput) {
            jsonOutput.textContent = JSON.stringify(data, null, 2);
        }
    }

    // Config & System Status Fetch
    async function loadSystemConfig() {
        try {
            const resp = await fetch('/api/config');
            if (!resp.ok) return;
            const config = await resp.json();

            if (thresholdSlider) {
                thresholdSlider.value = config.threshold;
                if (thresholdVal) thresholdVal.innerText = `${Math.round(config.threshold * 100)}%`;
            }

            if (document.getElementById('laya-url-input')) {
                if (config.laya_api_url) document.getElementById('laya-url-input').value = config.laya_api_url;
                if (config.laya_model) document.getElementById('laya-model-input').value = config.laya_model;
                if (config.openrouter_model) document.getElementById('openrouter-model-input').value = config.openrouter_model;
            }

            if (statusDot && statusText) {
                if (config.has_api_key) {
                    statusDot.className = 'status-dot';
                    statusText.innerText = `Live API Active (${config.provider})`;
                } else {
                    statusDot.className = 'status-dot simulated';
                    statusText.innerText = `Laya Probabilistic Engine (Demo Mode)`;
                }
            }
        } catch (e) {
            console.error(e);
        }
    }

    async function updateServerConfig(payload) {
        try {
            await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            loadSystemConfig();
        } catch (e) {
            console.error(e);
        }
    }

    // Config Form Handler
    const saveKeyBtn = document.getElementById('save-config-btn');
    if (saveKeyBtn) {
        saveKeyBtn.addEventListener('click', async () => {
            const layaKey = document.getElementById('laya-key-input') ? document.getElementById('laya-key-input').value.trim() : '';
            const layaUrl = document.getElementById('laya-url-input') ? document.getElementById('laya-url-input').value.trim() : '';
            const layaModel = document.getElementById('laya-model-input') ? document.getElementById('laya-model-input').value.trim() : '';
            const openrouterKey = document.getElementById('openrouter-key-input').value.trim();
            const openrouterModel = document.getElementById('openrouter-model-input').value.trim();
            const geminiKey = document.getElementById('gemini-key-input').value.trim();

            saveKeyBtn.disabled = true;
            saveKeyBtn.innerText = 'Saving Configuration...';

            await updateServerConfig({
                laya_api_key: layaKey,
                laya_api_url: layaUrl,
                laya_model: layaModel,
                openrouter_api_key: openrouterKey,
                openrouter_model: openrouterModel,
                gemini_api_key: geminiKey
            });

            saveKeyBtn.disabled = false;
            saveKeyBtn.innerText = 'Save System Settings';
            alert('Settings updated successfully!');
        });
    }

    // Initial Load & Auto-Run First Example
    loadSystemConfig();
    handleRouting();
});
