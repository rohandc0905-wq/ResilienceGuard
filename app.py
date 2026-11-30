
from flask import Flask, jsonify, render_template_string
import psutil
import time
import platform

app = Flask(__name__)

START_TIME = time.time()

CPU_LIMIT = 85
MEMORY_LIMIT = 85
DISK_LIMIT = 90

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ResilienceGuard | Monitoring</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #0b1120;
            color: #e5e7eb;
        }

        header {
            padding: 25px 40px;
            background: #111827;
            border-bottom: 1px solid #263247;
        }

        .header-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
        }

        h1 {
            margin: 0;
            color: #38bdf8;
        }

        .subtitle {
            color: #94a3b8;
            margin-top: 8px;
        }

        .status-pill {
            background: #064e3b;
            color: #4ade80;
            padding: 10px 18px;
            border-radius: 30px;
            font-weight: bold;
        }

        .status-warning {
            background: #78350f;
            color: #fbbf24;
        }

        main {
            padding: 30px 40px;
        }

        .section-title {
            margin-bottom: 20px;
            color: #cbd5e1;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
            gap: 20px;
        }

        .card {
            background: #151f32;
            border: 1px solid #263247;
            padding: 24px;
            border-radius: 16px;
            transition: 0.2s;
        }

        .card:hover {
            transform: translateY(-3px);
            border-color: #38bdf8;
        }

        .card-title {
            color: #94a3b8;
            font-size: 15px;
        }

        .value {
            font-size: 32px;
            font-weight: bold;
            margin: 15px 0;
        }

        .progress {
            height: 10px;
            background: #263247;
            border-radius: 20px;
            overflow: hidden;
        }

        .progress-bar {
            height: 100%;
            width: 0%;
            background: #38bdf8;
            border-radius: 20px;
            transition: width 0.5s;
        }

        .normal {
            background: #22c55e;
        }

        .warning {
            background: #f59e0b !important;
        }

        .critical {
            background: #ef4444 !important;
        }

        .card-note {
            color: #64748b;
            margin-top: 12px;
            font-size: 13px;
        }

        .alert-box {
            display: none;
            margin: 20px 0;
            padding: 16px;
            border-radius: 12px;
            background: #451a1a;
            border: 1px solid #ef4444;
            color: #fca5a5;
        }

        .info-grid {
            margin-top: 25px;
        }

        .info-card {
            background: #151f32;
            border: 1px solid #263247;
            border-radius: 16px;
            padding: 24px;
        }

        .info-card h3 {
            color: #94a3b8;
            margin-top: 0;
        }

        .info-value {
            font-size: 22px;
            font-weight: bold;
        }

        .chart-container {
            margin-top: 25px;
            background: #151f32;
            border: 1px solid #263247;
            border-radius: 16px;
            padding: 25px;
        }

        canvas {
            width: 100%;
            max-height: 300px;
        }

        footer {
            text-align: center;
            color: #64748b;
            padding: 25px;
            border-top: 1px solid #263247;
            margin-top: 30px;
        }

        @media (max-width: 600px) {
            header, main {
                padding: 20px;
            }

            .value {
                font-size: 27px;
            }
        }
    </style>
</head>

<body>

<header>
    <div class="header-content">
        <div>
            <h1>🛡️ ResilienceGuard</h1>
            <div class="subtitle">
                Automated DevOps System Monitoring
            </div>
        </div>

        <div id="statusBadge" class="status-pill">
            ● HEALTHY
        </div>
    </div>
</header>

<main>

    <h2 class="section-title">System Overview</h2>

    <div id="alertBox" class="alert-box"></div>

    <div class="grid">

        <div class="card">
            <div class="card-title">CPU Usage</div>
            <div class="value" id="cpuValue">0%</div>
            <div class="progress">
                <div id="cpuBar" class="progress-bar"></div>
            </div>
            <div class="card-note">Processor utilization</div>
        </div>

        <div class="card">
            <div class="card-title">Memory Usage</div>
            <div class="value" id="memoryValue">0%</div>
            <div class="progress">
                <div id="memoryBar" class="progress-bar"></div>
            </div>
            <div class="card-note">RAM utilization</div>
        </div>

        <div class="card">
            <div class="card-title">Disk Usage</div>
            <div class="value" id="diskValue">0%</div>
            <div class="progress">
                <div id="diskBar" class="progress-bar"></div>
            </div>
            <div class="card-note">Storage utilization</div>
        </div>

        <div class="card">
            <div class="card-title">System Status</div>
            <div class="value" id="systemStatus">HEALTHY</div>
            <div class="card-note">Resource health check</div>
        </div>

        <div class="card">
            <div class="card-title">Operating System</div>
            <div class="value" id="osValue">Loading...</div>
            <div class="card-note">Platform information</div>
        </div>

        <div class="card">
            <div class="card-title">Application Uptime</div>
            <div class="value" id="uptimeValue">0 min</div>
            <div class="card-note">Since application started</div>
        </div>

    </div>

    <div class="chart-container">
        <h2 class="section-title">Live Resource Monitoring</h2>
        <canvas id="chart"></canvas>
    </div>

    <div class="grid info-grid">

        <div class="info-card">
            <h3>Monitoring Interval</h3>
            <div class="info-value">5 Seconds</div>
        </div>

        <div class="info-card">
            <h3>Application</h3>
            <div class="info-value">ResilienceGuard</div>
        </div>

        <div class="info-card">
            <h3>Deployment</h3>
            <div class="info-value">Docker</div>
        </div>

    </div>

</main>

<footer>
    ResilienceGuard | DevOps Monitoring Project
    <br><br>
    Live system updates enabled
</footer>

<script>
    const historyData = {
        cpu: [],
        memory: [],
        disk: [],
        labels: []
    };

    const maxPoints = 20;

    function updateBar(id, value) {
        const bar = document.getElementById(id);
        bar.style.width = value + "%";

        bar.classList.remove("normal", "warning", "critical");

        if (value >= 90) {
            bar.classList.add("critical");
        } else if (value >= 75) {
            bar.classList.add("warning");
        } else {
            bar.classList.add("normal");
        }
    }

    function addHistory(value) {
        historyData.cpu.push(value.cpu);
        historyData.memory.push(value.memory);
        historyData.disk.push(value.disk);
        historyData.labels.push(new Date().toLocaleTimeString());

        if (historyData.cpu.length > maxPoints) {
            historyData.cpu.shift();
            historyData.memory.shift();
            historyData.disk.shift();
            historyData.labels.shift();
        }

        drawChart();
    }

    function drawChart() {
        const canvas = document.getElementById("chart");
        const ctx = canvas.getContext("2d");

        const width = canvas.clientWidth;
        const height = 260;

        canvas.width = width * window.devicePixelRatio;
        canvas.height = height * window.devicePixelRatio;

        ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

        ctx.clearRect(0, 0, width, height);

        const padding = 35;
        const graphWidth = width - padding * 2;
        const graphHeight = height - padding * 2;

        // Draw horizontal grid
        ctx.strokeStyle = "#263247";
        ctx.lineWidth = 1;

        for (let i = 0; i <= 4; i++) {
            const y = padding + (graphHeight * i / 4);

            ctx.beginPath();
            ctx.moveTo(padding, y);
            ctx.lineTo(width - padding, y);
            ctx.stroke();

            ctx.fillStyle = "#94a3b8";
            ctx.font = "12px Arial";
            ctx.fillText(100 - i * 25 + "%", 2, y + 4);
        }

        function drawLine(data, color) {
            if (data.length < 2) return;

            ctx.strokeStyle = color;
            ctx.lineWidth = 2.5;
            ctx.beginPath();

            data.forEach((value, index) => {
                const x = padding + (index / (maxPoints - 1)) * graphWidth;
                const y = padding + graphHeight - (value / 100) * graphHeight;

                if (index === 0) {
                    ctx.moveTo(x, y);
                } else {
                    ctx.lineTo(x, y);
                }
            });

            ctx.stroke();
        }

        drawLine(historyData.cpu, "#38bdf8");
        drawLine(historyData.memory, "#a78bfa");
        drawLine(historyData.disk, "#f59e0b");

        // Legend
        ctx.font = "13px Arial";

        ctx.fillStyle = "#38bdf8";
        ctx.fillText("CPU", padding, height - 5);

        ctx.fillStyle = "#a78bfa";
        ctx.fillText("Memory", padding + 60, height - 5);

        ctx.fillStyle = "#f59e0b";
        ctx.fillText("Disk", padding + 140, height - 5);
    }

    async function refreshMetrics() {
        try {
            const response = await fetch("/metrics");
            const data = await response.json();

            document.getElementById("cpuValue").textContent =
                data.cpu_percent + "%";

            document.getElementById("memoryValue").textContent =
                data.memory_percent + "%";

            document.getElementById("diskValue").textContent =
                data.disk_percent + "%";

            document.getElementById("systemStatus").textContent =
                data.status;

            document.getElementById("osValue").textContent =
                data.os_name;

            document.getElementById("uptimeValue").textContent =
                data.uptime;

            updateBar("cpuBar", data.cpu_percent);
            updateBar("memoryBar", data.memory_percent);
            updateBar("diskBar", data.disk_percent);

            const badge = document.getElementById("statusBadge");
            const alertBox = document.getElementById("alertBox");

            if (data.status === "WARNING") {
                badge.textContent = "● WARNING";
                badge.classList.add("status-warning");

                alertBox.style.display = "block";
                alertBox.textContent = "⚠ High resource usage detected! Check CPU, memory or disk.";
            } else {
                badge.textContent = "● HEALTHY";
                badge.classList.remove("status-warning");

                alertBox.style.display = "none";
            }

            addHistory({
                cpu: data.cpu_percent,
                memory: data.memory_percent,
                disk: data.disk_percent
            });

        } catch (error) {
            document.getElementById("statusBadge").textContent =
                "● CONNECTION ERROR";

            document.getElementById("statusBadge").classList.add("status-warning");
        }
    }

    refreshMetrics();
    setInterval(refreshMetrics, 5000);

    window.addEventListener("resize", drawChart);
</script>

</body>
</html>
"""

def get_system_metrics():

    cpu = psutil.cpu_percent(interval=0.3)
    memory = psutil.virtual_memory().percent

    disk = psutil.disk_usage("/").percent

    if cpu > CPU_LIMIT or memory > MEMORY_LIMIT or disk > DISK_LIMIT:
        status = "WARNING"
    else:
        status = "HEALTHY"

    uptime_seconds = int(time.time() - START_TIME)

    hours = uptime_seconds // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60

    uptime = f"{hours}h {minutes}m {seconds}s"

    return cpu, memory, disk, status, uptime


@app.route("/")
def dashboard():
    return render_template_string(HTML)


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "ResilienceGuard",
        "timestamp": time.time()
    })


@app.route("/metrics")
def metrics():

    cpu, memory, disk, status, uptime = get_system_metrics()

    return jsonify({
        "cpu_percent": cpu,
        "memory_percent": memory,
        "disk_percent": disk,
        "status": status,
        "uptime": uptime,
        "os_name": platform.system()
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
