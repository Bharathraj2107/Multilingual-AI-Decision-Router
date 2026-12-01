class ArchitectureDiagram {
    constructor(canvasId) {
        self = this;
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        this.ctx = this.canvas.getContext('2d');
        this.activeRoute = null; // 'auto' or 'clarification'
        this.topCategory = "Billing";
        this.confidence = 0.88;
        this.threshold = 0.85;

        this.animFrame = null;
        this.offset = 0;

        this.resize();
        window.addEventListener('resize', () => this.resize());
        this.startAnimation();
    }

    resize() {
        if (!this.canvas) return;
        const rect = this.canvas.parentElement.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height || 380;
        this.draw();
    }

    setRouteState(action, topCat, conf, threshold) {
        this.activeRoute = (action === 'AUTO_ROUTE') ? 'auto' : 'clarification';
        this.topCategory = topCat || "Billing";
        this.confidence = conf || 0.88;
        this.threshold = threshold || 0.85;
        this.draw();
    }

    startAnimation() {
        const loop = () => {
            this.offset = (this.offset + 1) % 40;
            this.draw();
            this.animFrame = requestAnimationFrame(loop);
        };
        loop();
    }

    draw() {
        if (!this.ctx) return;
        const ctx = this.ctx;
        const w = this.canvas.width;
        const h = this.canvas.height;

        ctx.clearRect(0, 0, w, h);

        const centerX = w / 2;

        // Node dimensions
        const boxW = 190;
        const boxH = 46;

        // Node positions
        const nInput = { x: centerX, y: 40, label: "Multilingual Input", sub: "Text Query" };
        const nModel = { x: centerX, y: 125, label: "Laya Decision Model", sub: "Probabilistic Core" };

        const leftX = centerX - 140;
        const rightX = centerX + 140;

        const nThreshLeft = { x: leftX, y: 220, label: `≥ ${Math.round(this.threshold * 100)}% Confidence`, sub: "Auto-Route Path" };
        const nThreshRight = { x: rightX, y: 220, label: `< ${Math.round(this.threshold * 100)}% Confidence`, sub: "Clarification Path" };

        const nAutoWorkflow = { x: leftX, y: 315, label: `${this.topCategory} Workflow`, sub: "Automated Action" };
        const nClarify = { x: rightX, y: 315, label: "LLM Clarification", sub: "Interactive Question" };

        // Connectors
        this.drawConnector(nInput, nModel, true);

        // Branching connectors
        const isAuto = (this.activeRoute === 'auto');
        const isClarify = (this.activeRoute === 'clarification');

        this.drawConnector(nModel, nThreshLeft, isAuto);
        this.drawConnector(nModel, nThreshRight, isClarify);

        this.drawConnector(nThreshLeft, nAutoWorkflow, isAuto);
        this.drawConnector(nThreshRight, nClarify, isClarify);

        // Draw Nodes
        this.drawNode(nInput, false, "#6366f1");
        this.drawNode(nModel, false, "#8b5cf6");

        this.drawNode(nThreshLeft, isAuto, isAuto ? "#10b981" : "#4b5563");
        this.drawNode(nThreshRight, isClarify, isClarify ? "#f59e0b" : "#4b5563");

        this.drawNode(nAutoWorkflow, isAuto, isAuto ? "#10b981" : "#374151");
        this.drawNode(nClarify, isClarify, isClarify ? "#f59e0b" : "#374151");

        // Probabilities Pill Callout above branch
        if (this.confidence !== null) {
            ctx.fillStyle = "rgba(15, 23, 42, 0.9)";
            ctx.strokeStyle = "rgba(255, 255, 255, 0.15)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.roundRect(centerX - 70, 160, 140, 26, 13);
            ctx.fill();
            ctx.stroke();

            ctx.fillStyle = "#c7d2fe";
            ctx.font = "600 11px Outfit, sans-serif";
            ctx.textAlign = "center";
            ctx.fillText(`Top: ${Math.round(this.confidence * 100)}% (${this.topCategory})`, centerX, 177);
        }
    }

    drawConnector(p1, p2, active) {
        const ctx = this.ctx;
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(p1.x, p1.y + 23);
        ctx.lineTo(p2.x, p2.y - 23);

        ctx.lineWidth = active ? 3 : 1.5;
        ctx.strokeStyle = active ? "#38bdf8" : "rgba(255, 255, 255, 0.15)";
        if (active) {
            ctx.setLineDash([8, 6]);
            ctx.lineDashOffset = -this.offset;
        } else {
            ctx.setLineDash([]);
        }
        ctx.stroke();
        ctx.restore();
    }

    drawNode(node, active, accentColor) {
        const ctx = this.ctx;
        const w = 190;
        const h = 46;
        const x = node.x - w / 2;
        const y = node.y - h / 2;

        ctx.save();

        // Glow
        if (active) {
            ctx.shadowColor = accentColor;
            ctx.shadowBlur = 18;
        }

        // Fill
        ctx.fillStyle = active ? "rgba(17, 24, 39, 0.95)" : "rgba(15, 23, 42, 0.75)";
        ctx.strokeStyle = active ? accentColor : "rgba(255, 255, 255, 0.1)";
        ctx.lineWidth = active ? 2 : 1;

        ctx.beginPath();
        ctx.roundRect(x, y, w, h, 10);
        ctx.fill();
        ctx.stroke();

        ctx.shadowBlur = 0;

        // Header Text
        ctx.fillStyle = active ? "#ffffff" : "#d1d5db";
        ctx.font = "700 13px Outfit, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(node.label, node.x, node.y - 3);

        // Sub Text
        ctx.fillStyle = active ? accentColor : "#9ca3af";
        ctx.font = "400 10px Inter, sans-serif";
        ctx.fillText(node.sub, node.x, node.y + 13);

        ctx.restore();
    }
}

window.ArchitectureDiagram = ArchitectureDiagram;
