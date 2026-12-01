class EvaluatorUI {
    constructor() {
        this.runBtn = document.getElementById('run-eval-btn');
        this.evalThresholdSlider = document.getElementById('eval-threshold-slider');
        this.evalThresholdVal = document.getElementById('eval-threshold-val');
        this.summaryTableBody = document.getElementById('eval-summary-body');
        this.detailsTableBody = document.getElementById('eval-details-body');
        
        this.metricAccuracy = document.getElementById('metric-accuracy');
        this.metricAutoRate = document.getElementById('metric-autorate');
        this.metricConfidence = document.getElementById('metric-confidence');
        this.metricLatency = document.getElementById('metric-latency');

        this.initEvents();
    }

    initEvents() {
        if (this.evalThresholdSlider) {
            this.evalThresholdSlider.addEventListener('input', (e) => {
                if (this.evalThresholdVal) {
                    this.evalThresholdVal.innerText = `${Math.round(e.target.value * 100)}%`;
                }
            });
        }

        if (this.runBtn) {
            this.runBtn.addEventListener('click', () => this.runEvaluation());
        }
    }

    async runEvaluation() {
        const threshold = this.evalThresholdSlider ? parseFloat(this.evalThresholdSlider.value) : 0.85;
        this.runBtn.disabled = true;
        this.runBtn.innerHTML = '<span>⚡</span> Evaluating Dataset...';

        try {
            const resp = await fetch(`/api/evaluate?threshold=${threshold}`);
            if (!resp.ok) throw new Error('Evaluation failed');
            const data = await resp.json();
            this.renderResults(data);
        } catch (err) {
            console.error(err);
            alert('Evaluation error: ' + err.message);
        } finally {
            this.runBtn.disabled = false;
            this.runBtn.innerHTML = '<span>🚀</span> Run Full Multilingual Benchmark';
        }
    }

    renderResults(data) {
        // Update metric cards
        if (this.metricAccuracy) this.metricAccuracy.innerText = `${data.overall_accuracy}%`;
        if (this.metricAutoRate) this.metricAutoRate.innerText = `${data.auto_route_rate}%`;
        if (this.metricConfidence) this.metricConfidence.innerText = `${Math.round(data.mean_confidence * 100)}%`;
        if (this.metricLatency) this.metricLatency.innerText = `${data.execution_time_total_ms}ms`;

        // Render By Language Summary Table
        if (this.summaryTableBody) {
            this.summaryTableBody.innerHTML = '';
            data.by_language.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${item.flag} ${item.language}</strong></td>
                    <td>${item.total_samples}</td>
                    <td>${item.correct_samples} / ${item.total_samples}</td>
                    <td><span class="badge-acc">${item.accuracy}%</span></td>
                    <td><strong>${Math.round(item.mean_probability * 100)}%</strong></td>
                    <td><span style="color:#10b981">${item.auto_route_count} Auto</span> / <span style="color:#f59e0b">${item.clarification_count} Clarify</span></td>
                    <td>${item.avg_latency_ms} ms</td>
                `;
                this.summaryTableBody.appendChild(tr);
            });
        }

        // Render Detailed Results Table
        if (this.detailsTableBody) {
            this.detailsTableBody.innerHTML = '';
            data.detailed_results.forEach(item => {
                const tr = document.createElement('tr');
                const statusBadge = item.is_correct 
                    ? `<span style="color:#10b981; font-weight:700;">✓ Correct</span>`
                    : `<span style="color:#f43f5e; font-weight:700;">✗ Misclassified</span>`;

                const actionBadge = item.action === 'AUTO_ROUTE'
                    ? `<span style="background:rgba(16,185,129,0.15); color:#34d399; padding:3px 8px; border-radius:12px; font-size:0.75rem;">Auto-Route</span>`
                    : `<span style="background:rgba(245,158,11,0.15); color:#f59e0b; padding:3px 8px; border-radius:12px; font-size:0.75rem;">LLM Clarification</span>`;

                const codeMixTag = item.is_code_mixed ? `<span class="code-mix-badge" style="margin-left:4px; font-size:0.7rem; padding:2px 6px;">Code-Mixed</span>` : '';

                tr.innerHTML = `
                    <td>${item.flag} ${item.language} ${codeMixTag}</td>
                    <td style="max-width:300px; font-size:0.85rem;">"${item.input_text}"</td>
                    <td><span style="color:#9ca3af">${item.expected_category}</span></td>
                    <td><strong>${item.predicted_category}</strong></td>
                    <td><strong>${Math.round(item.confidence * 100)}%</strong></td>
                    <td>${statusBadge}</td>
                    <td>${actionBadge}</td>
                `;
                this.detailsTableBody.appendChild(tr);
            });
        }
    }
}

window.EvaluatorUI = EvaluatorUI;
