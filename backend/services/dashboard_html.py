import json


def get_darkosync_dashboard_html(token: str) -> str:
    """
    Retorna el documento HTML5 unificado del Dashboard Ejecutivo y Consola de Control DarkoSync IoT,
    con diseño idéntico al mockup aprobado (Negro carbón, verde esmeralda neón #00e575, gris plata),
    pantalla 240x240 de El Bicho integrada, flujo real de venta, QR bancario BNB real, BYOK y telemetría ESP32.
    """
    token_json = json.dumps(token)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DarkoSync — Resumen del Negocio & Tótems IoT</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-base: #070a0e;
            --bg-sidebar: #090e13;
            --bg-card: #0e151c;
            --bg-card-hover: #121c25;
            --border: #18232d;
            --border-highlight: #223444;
            --primary: #00e575;
            --primary-glow: rgba(0, 229, 117, 0.22);
            --primary-dim: #059669;
            --text-main: #f8fafc;
            --text-muted: #8496a7;
            --text-sub: #57697a;
            --badge-green-bg: rgba(0, 229, 117, 0.12);
            --badge-green-text: #00e575;
            --badge-warn-bg: rgba(245, 158, 11, 0.15);
            --badge-warn-text: #fbbf24;
            --badge-danger-bg: rgba(239, 68, 68, 0.15);
            --badge-danger-text: #f87171;
            --card-radius: 14px;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            background-color: var(--bg-base);
            color: var(--text-main);
            font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
            display: flex;
            min-height: 100vh;
            overflow-x: hidden;
            letter-spacing: -0.01em;
        }}

        /* SIDEBAR */
        aside.sidebar {{
            width: 250px;
            background: var(--bg-sidebar);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            padding: 24px 18px;
            position: fixed;
            top: 0;
            bottom: 0;
            left: 0;
            z-index: 100;
        }}

        .brand {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 34px;
            padding-left: 6px;
            cursor: pointer;
        }}

        .brand-icon {{
            width: 32px;
            height: 32px;
            background: linear-gradient(135deg, #00e575 0%, #059669 100%);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 0 16px var(--primary-glow);
        }}

        .brand-icon svg {{
            width: 20px;
            height: 20px;
            fill: #070a0e;
        }}

        .brand-title {{
            font-size: 1.15rem;
            font-weight: 800;
            letter-spacing: 0.5px;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 4px;
        }}

        .nav-list {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 6px;
            flex-grow: 1;
        }}

        .nav-item a {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 14px;
            border-radius: 10px;
            color: var(--text-muted);
            text-decoration: none;
            font-size: 0.91rem;
            font-weight: 500;
            transition: all 0.15s ease;
            cursor: pointer;
        }}

        .nav-item a:hover {{
            background: var(--bg-card);
            color: var(--text-main);
        }}

        .nav-item.active a {{
            background: rgba(0, 229, 117, 0.12);
            color: var(--primary);
            font-weight: 700;
            border-left: 3px solid var(--primary);
        }}

        .nav-icon {{
            width: 18px;
            height: 18px;
            opacity: 0.85;
        }}

        .nav-item.active .nav-icon {{
            opacity: 1;
            filter: drop-shadow(0 0 6px var(--primary-glow));
        }}

        .nav-badge {{
            margin-left: auto;
            background: var(--primary);
            color: #070a0e;
            font-size: 0.72rem;
            font-weight: 800;
            padding: 2px 7px;
            border-radius: 999px;
        }}

        .sidebar-footer {{
            padding-top: 18px;
            border-top: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}

        .footer-tag {{
            font-size: 0.74rem;
            color: var(--text-sub);
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        /* MAIN CONTENT */
        main.main-content {{
            margin-left: 250px;
            flex-grow: 1;
            padding: 32px 36px 48px;
            max-width: 1440px;
        }}

        /* TOPBAR */
        header.topbar {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 18px;
            margin-bottom: 28px;
        }}

        .header-title h1 {{
            font-size: 1.65rem;
            font-weight: 800;
            color: #ffffff;
            margin-bottom: 4px;
        }}

        .header-title p {{
            font-size: 0.90rem;
            color: var(--text-muted);
        }}

        .top-controls {{
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
        }}

        .filter-pill {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            color: var(--text-main);
            padding: 8px 14px;
            border-radius: 10px;
            font-size: 0.84rem;
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
        }}

        .admin-profile {{
            display: flex;
            align-items: center;
            gap: 10px;
            background: var(--bg-card);
            border: 1px solid var(--border);
            padding: 6px 14px 6px 8px;
            border-radius: 10px;
        }}

        .admin-avatar {{
            width: 32px;
            height: 32px;
            border-radius: 8px;
            background: #1e293b;
            color: #f1f5f9;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.82rem;
            border: 1px solid #334155;
        }}

        .admin-name {{
            font-size: 0.85rem;
            font-weight: 600;
        }}

        /* TAB VIEWS */
        .tab-content {{
            display: block;
        }}

        /* GRID ROWS - DASHBOARD VIEW */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 18px;
            margin-bottom: 24px;
        }}

        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 20px 22px;
            display: flex;
            flex-direction: column;
            gap: 14px;
            transition: transform 0.15s, border-color 0.15s;
        }}

        .kpi-card:hover {{
            border-color: var(--border-highlight);
            transform: translateY(-2px);
        }}

        .kpi-top {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .kpi-icon-wrap {{
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: rgba(0, 229, 117, 0.10);
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .kpi-icon-wrap svg {{
            width: 20px;
            height: 20px;
            stroke: var(--primary);
        }}

        .kpi-label {{
            font-size: 0.83rem;
            color: var(--text-muted);
            font-weight: 500;
        }}

        .kpi-value {{
            font-size: 1.85rem;
            font-weight: 800;
            color: #ffffff;
            line-height: 1.1;
        }}

        .kpi-trend {{
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 0.78rem;
            color: var(--primary);
            font-weight: 600;
        }}

        .kpi-trend-sub {{
            color: var(--text-sub);
            font-weight: 400;
        }}

        /* ROW 2: COMMERCIAL INTELLIGENCE */
        .mid-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr 1.08fr;
            gap: 20px;
            margin-bottom: 24px;
        }}

        .section-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 22px 24px;
            display: flex;
            flex-direction: column;
            margin-bottom: 20px;
        }}

        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }}

        .card-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: #ffffff;
        }}

        .card-action {{
            color: var(--primary);
            font-size: 0.80rem;
            text-decoration: none;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 4px;
            cursor: pointer;
        }}

        .card-subtext {{
            font-size: 0.79rem;
            color: var(--text-muted);
            margin-bottom: 18px;
        }}

        /* FUNNEL */
        .funnel-list {{
            display: flex;
            flex-direction: column;
            gap: 14px;
            flex-grow: 1;
        }}

        .funnel-item {{
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .funnel-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.82rem;
        }}

        .funnel-label {{
            display: flex;
            align-items: center;
            gap: 8px;
            color: var(--text-main);
            font-weight: 500;
        }}

        .funnel-counts {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            color: var(--text-muted);
        }}

        .funnel-counts strong {{
            color: #ffffff;
            margin-right: 6px;
        }}

        .funnel-bar-bg {{
            height: 7px;
            background: #18232e;
            border-radius: 999px;
            overflow: hidden;
        }}

        .funnel-bar-fill {{
            height: 100%;
            background: linear-gradient(90deg, #059669 0%, #00e575 100%);
            border-radius: 999px;
            transition: width 0.6s cubic-bezier(0.16, 1, 0.3, 1);
        }}

        .info-footer {{
            margin-top: 16px;
            padding-top: 12px;
            border-top: 1px solid var(--border);
            font-size: 0.73rem;
            color: var(--text-sub);
            display: flex;
            align-items: flex-start;
            gap: 6px;
        }}

        /* TOP PRODUCTS */
        .top-products-list {{
            display: flex;
            flex-direction: column;
            gap: 12px;
            flex-grow: 1;
        }}

        .product-row {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px;
            background: rgba(15, 23, 42, 0.5);
            border: 1px solid rgba(255, 255, 255, 0.03);
            border-radius: 10px;
        }}

        .product-rank {{
            width: 24px;
            height: 24px;
            border-radius: 6px;
            background: #18232e;
            color: var(--primary);
            font-weight: 700;
            font-size: 0.78rem;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .product-thumb {{
            width: 44px;
            height: 44px;
            border-radius: 8px;
            object-fit: cover;
            border: 1px solid var(--border);
            background: #070a0e;
        }}

        .product-info {{
            flex-grow: 1;
        }}

        .product-name {{
            font-size: 0.86rem;
            font-weight: 600;
            color: #ffffff;
        }}

        .product-queries {{
            font-size: 0.75rem;
            color: var(--text-muted);
        }}

        .product-share {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            font-weight: 700;
            color: var(--primary);
        }}

        /* REVENUE AREA CHART */
        .chart-box {{
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            margin-top: 10px;
        }}

        .revenue-total-row {{
            display: flex;
            align-items: baseline;
            gap: 10px;
            margin-bottom: 12px;
        }}

        .revenue-total {{
            font-size: 1.85rem;
            font-weight: 800;
            color: #ffffff;
        }}

        .chart-container {{
            width: 100%;
            height: 155px;
            position: relative;
        }}

        svg.sales-svg {{
            width: 100%;
            height: 100%;
            overflow: visible;
        }}

        /* ROW 3: IOT HARDWARE & ALERTS */
        .bottom-grid {{
            display: grid;
            grid-template-columns: 1.4fr 1fr;
            gap: 20px;
        }}

        .iot-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 6px;
        }}

        .iot-table tr {{
            border-bottom: 1px solid var(--border);
        }}

        .iot-table tr:last-child {{
            border-bottom: none;
        }}

        .iot-table td {{
            padding: 12px 6px;
            font-size: 0.85rem;
        }}

        .iot-node-label {{
            display: flex;
            align-items: center;
            gap: 10px;
            color: var(--text-main);
            font-weight: 500;
        }}

        .iot-node-val {{
            font-family: 'JetBrains Mono', monospace;
            color: #ffffff;
            font-weight: 600;
        }}

        .status-pill {{
            font-size: 0.72rem;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
            display: inline-block;
        }}

        .status-pill.normal {{
            background: var(--badge-green-bg);
            color: var(--badge-green-text);
        }}

        .status-pill.warn {{
            background: var(--badge-warn-bg);
            color: var(--badge-warn-text);
        }}

        .status-pill.danger {{
            background: var(--badge-danger-bg);
            color: var(--badge-danger-text);
        }}

        /* ALERTS */
        .alerts-list {{
            display: flex;
            flex-direction: column;
            gap: 10px;
            margin-top: 6px;
        }}

        .alert-card {{
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 12px 14px;
            background: rgba(15, 23, 42, 0.4);
            border: 1px solid var(--border);
            border-radius: 10px;
            text-decoration: none;
            color: inherit;
            transition: all 0.15s;
        }}

        .alert-card:hover {{
            border-color: var(--border-highlight);
            background: var(--bg-card-hover);
        }}

        .alert-icon {{
            width: 32px;
            height: 32px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}

        .alert-icon.warn {{
            background: var(--badge-warn-bg);
            color: var(--badge-warn-text);
        }}

        .alert-icon.danger {{
            background: var(--badge-danger-bg);
            color: var(--badge-danger-text);
        }}

        .alert-body {{
            flex-grow: 1;
        }}

        .alert-title {{
            font-size: 0.85rem;
            font-weight: 600;
            color: #ffffff;
        }}

        .alert-time {{
            font-size: 0.75rem;
            color: var(--text-muted);
        }}

        .alert-arrow {{
            color: var(--text-sub);
            font-size: 1.1rem;
        }}

        /* ==============================================================
           ESTILOS DE LA CONSOLA DEL TÓTEM (SIMULADOR EN VERDE DARKOYSNC)
           ============================================================== */
        .sim-grid {{
            display: grid;
            grid-template-columns: 290px 1fr;
            gap: 22px;
            margin-top: 6px;
        }}

        .tft-card {{
            background: #090e13;
            border: 2px solid #1a2936;
            border-radius: 18px;
            padding: 18px;
            display: flex;
            flex-direction: column;
            gap: 12px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6);
        }}

        .tft-screen {{
            width: 240px;
            height: 240px;
            background: #000000;
            border: 3px solid #10b981;
            box-shadow: 0 0 20px rgba(0, 229, 117, 0.25);
            margin: 0 auto;
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .tft-screen img {{
            width: 240px;
            height: 240px;
            object-fit: cover;
            display: none;
        }}

        .tft-face {{
            width: 100%;
            height: 100%;
            background: #06090e;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            position: relative;
        }}

        .robot-eyes {{
            display: flex;
            gap: 34px;
            margin-bottom: 22px;
        }}

        .robot-eye {{
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: #00e575;
            box-shadow: 0 0 20px #00e575;
            transition: all 0.25s ease;
        }}

        .robot-mouth {{
            width: 46px;
            height: 8px;
            border-radius: 4px;
            background: #00e575;
            box-shadow: 0 0 14px #00e575;
            transition: all 0.15s ease;
        }}

        .robot-state-pill {{
            position: absolute;
            bottom: 12px;
            font-size: 0.68rem;
            font-weight: 800;
            letter-spacing: 0.5px;
            padding: 2px 8px;
            border-radius: 999px;
            color: #00e575;
            border: 1px solid rgba(0, 229, 117, 0.4);
            background: rgba(0, 0, 0, 0.6);
        }}

        /* Animaciones según estado */
        .tft-face[data-state="IDLE"] .robot-eye {{
            animation: blinkIdle 3.6s infinite ease-in-out;
        }}

        .tft-face[data-state="LISTENING"] .robot-eye {{
            background: #22c55e;
            box-shadow: 0 0 24px #22c55e;
            transform: scale(1.12);
        }}

        .tft-face[data-state="LISTENING"] .robot-mouth {{
            width: 24px;
            height: 14px;
            border-radius: 50%;
            background: #22c55e;
        }}

        .tft-face[data-state="THINKING"] .robot-eye {{
            background: #f59e0b;
            box-shadow: 0 0 22px #f59e0b;
            transform: translate(0, -6px);
        }}

        .tft-face[data-state="THINKING"] .robot-mouth {{
            width: 32px;
            height: 8px;
            background: #f59e0b;
            animation: thinkMouth 0.8s infinite alternate;
        }}

        .tft-face[data-state="SPEAKING"] .robot-eye {{
            background: #38bdf8;
            box-shadow: 0 0 24px #38bdf8;
            height: 46px;
        }}

        .tft-face[data-state="SPEAKING"] .robot-mouth {{
            width: 54px;
            background: #38bdf8;
            border-radius: 8px 8px 24px 24px;
            animation: talkMouth 0.22s infinite alternate ease-in-out;
        }}

        @keyframes blinkIdle {{
            0%, 46%, 50%, 96%, 100% {{ transform: scaleY(1); }}
            48%, 98% {{ transform: scaleY(0.08); }}
        }}

        @keyframes thinkMouth {{
            0% {{ transform: translateX(-4px); }}
            100% {{ transform: translateX(4px); }}
        }}

        @keyframes talkMouth {{
            0% {{ height: 8px; transform: scaleX(0.85); }}
            100% {{ height: 26px; transform: scaleX(1.05); }}
        }}

        .tft-paid-overlay {{
            display: none;
            width: 100%;
            height: 100%;
            background: linear-gradient(160deg, #064e3b 0%, #15803d 100%);
            color: #ffffff;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 14px;
            text-align: center;
        }}

        .paid-happy-eyes {{
            display: flex;
            gap: 20px;
            margin-bottom: 6px;
        }}

        .paid-happy-eye {{
            width: 24px;
            height: 14px;
            border-top: 4px solid #bbf7d0;
            border-radius: 20px 20px 0 0;
        }}

        .back-face-btn {{
            display: none;
            width: 100%;
            padding: 8px;
            font-size: 0.78rem;
            text-align: center;
            background: #090e13;
            border: 1px solid var(--border);
            color: #cbd5e1;
            border-radius: 8px;
            cursor: pointer;
        }}

        .back-face-btn:hover {{
            border-color: var(--primary);
            color: var(--primary);
        }}

        /* CONTROLES DEL SIMULADOR */
        .controls-panel {{
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        .sim-box {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 18px 22px;
        }}

        .sim-box-title {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}

        .sim-box-title strong {{
            font-size: 0.95rem;
            color: #ffffff;
        }}

        .input-group {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}

        input.darko-input {{
            background: #070a0e;
            border: 1px solid var(--border);
            color: #ffffff;
            padding: 10px 14px;
            border-radius: 10px;
            font-size: 0.88rem;
            flex-grow: 1;
            outline: none;
            transition: border-color 0.15s;
        }}

        input.darko-input:focus {{
            border-color: var(--primary);
        }}

        select.darko-select {{
            background: #070a0e;
            border: 1px solid var(--border);
            color: #ffffff;
            padding: 10px 14px;
            border-radius: 10px;
            font-size: 0.88rem;
            outline: none;
        }}

        button.btn-primary {{
            background: var(--primary);
            color: #070a0e;
            font-weight: 700;
            border: none;
            padding: 10px 18px;
            border-radius: 10px;
            font-size: 0.88rem;
            cursor: pointer;
            transition: all 0.15s;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        button.btn-primary:hover {{
            background: #10f082;
            box-shadow: 0 0 14px var(--primary-glow);
        }}

        button.btn-secondary {{
            background: #070a0e;
            border: 1px solid var(--border);
            color: var(--text-main);
            padding: 10px 16px;
            border-radius: 10px;
            font-size: 0.88rem;
            cursor: pointer;
            transition: all 0.15s;
        }}

        button.btn-secondary:hover {{
            border-color: var(--border-highlight);
        }}

        button.btn-pay {{
            background: #15803d;
            color: #ffffff;
            font-weight: 700;
            border: 1px solid #22c55e;
            padding: 10px 18px;
            border-radius: 10px;
            font-size: 0.88rem;
            cursor: pointer;
            transition: all 0.15s;
        }}

        button.btn-pay:hover {{
            background: #16a34a;
        }}

        .chip-group {{
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 10px;
            flex-wrap: wrap;
        }}

        .chip-tag {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border);
            color: var(--text-muted);
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.77rem;
            cursor: pointer;
            transition: all 0.15s;
        }}

        .chip-tag:hover {{
            border-color: var(--primary);
            color: var(--primary);
        }}

        .hw-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-top: 10px;
        }}

        .hw-btn {{
            background: #070a0e;
            border: 1px solid var(--border);
            color: #ffffff;
            padding: 10px;
            border-radius: 10px;
            font-size: 0.80rem;
            text-align: left;
            cursor: pointer;
            transition: all 0.15s;
        }}

        .hw-btn:hover {{
            border-color: var(--primary);
        }}

        .hw-btn small {{
            display: block;
            color: var(--text-sub);
            font-size: 0.70rem;
            margin-top: 2px;
        }}

        /* LOG CONSOLE */
        .log-panel {{
            background: #04070a;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 14px;
            height: 240px;
            overflow-y: auto;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.80rem;
            display: flex;
            flex-direction: column-reverse;
            gap: 6px;
        }}

        .log-entry {{
            color: #cbd5e1;
            line-height: 1.4;
        }}

        .log-entry.binary {{
            color: var(--primary);
        }}

        /* DATA TABLES & EXPANDED VIEWS */
        .table-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 24px;
            margin-bottom: 24px;
            overflow-x: auto;
        }}

        .table-toolbar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
            flex-wrap: wrap;
            gap: 12px;
        }}

        .search-input-wrap {{
            position: relative;
            min-width: 260px;
        }}

        .search-input-wrap input {{
            width: 100%;
            background: #06090d;
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 8px 12px 8px 34px;
            color: #ffffff;
            font-size: 0.82rem;
            outline: none;
            transition: all 0.2s;
        }}

        .search-input-wrap input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 10px var(--primary-glow);
        }}

        .search-input-wrap svg {{
            position: absolute;
            left: 10px;
            top: 50%;
            transform: translateY(-50%);
            width: 15px;
            height: 15px;
            stroke: var(--text-sub);
        }}

        .darko-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.84rem;
            text-align: left;
        }}

        .darko-table th {{
            background: #080c10;
            color: var(--text-muted);
            font-weight: 600;
            padding: 12px 14px;
            border-bottom: 1px solid var(--border);
            white-space: nowrap;
            letter-spacing: 0.3px;
        }}

        .darko-table td {{
            padding: 13px 14px;
            border-bottom: 1px solid rgba(24, 35, 45, 0.6);
            color: var(--text-main);
            vertical-align: middle;
        }}

        .darko-table tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}

        .tbl-thumb {{
            width: 44px;
            height: 44px;
            border-radius: 8px;
            object-fit: cover;
            border: 1px solid var(--border);
            background: #06090d;
            transition: transform 0.2s;
        }}

        .tbl-thumb:hover {{
            transform: scale(1.15);
            border-color: var(--primary);
        }}

        .badge-rag-synced {{
            background: rgba(0, 229, 117, 0.12);
            color: #00e575;
            border: 1px solid rgba(0, 229, 117, 0.35);
            padding: 3px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }}

        .badge-rag-pending {{
            background: rgba(245, 158, 11, 0.12);
            color: #fbbf24;
            border: 1px solid rgba(245, 158, 11, 0.35);
            padding: 3px 8px;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }}

        .btn-table-action {{
            background: rgba(0, 229, 117, 0.10);
            border: 1px solid rgba(0, 229, 117, 0.3);
            color: #00e575;
            border-radius: 8px;
            padding: 6px 12px;
            font-size: 0.76rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.15s ease;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            white-space: nowrap;
        }}

        .btn-table-action:hover {{
            background: #00e575;
            color: #070a0e;
            box-shadow: 0 0 12px var(--primary-glow);
        }}

        .device-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
            gap: 20px;
            margin-bottom: 24px;
        }}

        .device-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 22px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            position: relative;
            transition: all 0.2s;
        }}

        .device-card:hover {{
            border-color: var(--border-highlight);
            box-shadow: 0 8px 24px rgba(0,0,0,0.3);
        }}

        .device-card-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
        }}

        .device-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .device-sub {{
            font-size: 0.77rem;
            color: var(--text-muted);
            margin-top: 3px;
            font-family: 'JetBrains Mono', monospace;
        }}

        .device-specs-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            background: #06090d;
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 12px;
        }}

        .device-spec-item {{
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}

        .device-spec-label {{
            font-size: 0.70rem;
            color: var(--text-sub);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .device-spec-val {{
            font-size: 0.84rem;
            font-weight: 600;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 4px;
        }}

        .device-actions {{
            display: flex;
            gap: 8px;
            margin-top: auto;
        }}

        .arch-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 22px;
            margin-bottom: 24px;
        }}

        .arch-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 16px;
            margin-top: 14px;
        }}

        .arch-item {{
            background: #06090d;
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 14px;
        }}

        .arch-item h4 {{
            font-size: 0.88rem;
            color: var(--primary);
            margin-bottom: 6px;
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .arch-item ul {{
            list-style: none;
            padding: 0;
            display: flex;
            flex-direction: column;
            gap: 4px;
            font-size: 0.78rem;
            color: var(--text-muted);
            line-height: 1.45;
        }}

        .arch-item ul strong {{
            color: #ffffff;
        }}

        @media (max-width: 1200px) {{
            .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
            .mid-grid {{ grid-template-columns: 1fr; }}
            .bottom-grid {{ grid-template-columns: 1fr; }}
            .sim-grid {{ grid-template-columns: 1fr; }}
            .device-grid {{ grid-template-columns: 1fr; }}
        }}

        /* PRODUCT EDITOR WORKSPACE */
        .product-editor-grid {{
            display: grid;
            grid-template-columns: 1.8fr 1fr;
            gap: 24px;
            align-items: start;
        }}

        .editor-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--card-radius);
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 18px;
        }}

        .editor-card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(24, 35, 45, 0.7);
        }}

        .editor-card-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .editor-card-desc {{
            font-size: 0.80rem;
            color: var(--text-muted);
            margin-top: 2px;
        }}

        .st7789-preview-box {{
            width: 240px;
            height: 240px;
            background: #000000;
            border: 2px solid var(--primary);
            border-radius: 12px;
            box-shadow: 0 0 24px rgba(0, 229, 117, 0.2);
            margin: 0 auto 16px auto;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }}

        .st7789-preview-box img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}

        .st7789-screen-tag {{
            position: absolute;
            bottom: 8px;
            right: 8px;
            background: rgba(0, 0, 0, 0.75);
            border: 1px solid rgba(0, 229, 117, 0.4);
            color: var(--primary);
            font-size: 0.68rem;
            font-family: 'JetBrains Mono', monospace;
            padding: 2px 6px;
            border-radius: 4px;
        }}

        @media (max-width: 1024px) {{
            .product-editor-grid {{
                grid-template-columns: 1fr;
            }}
        }}

        /* MODAL DARKOSYNC CRUD */
        .modal-backdrop {{
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(4, 7, 10, 0.88);
            backdrop-filter: blur(8px);
            z-index: 1000;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .modal-backdrop.active {{
            display: flex;
        }}
        .modal-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-highlight);
            border-radius: var(--card-radius);
            width: 100%;
            max-width: 780px;
            max-height: 90vh;
            display: flex;
            flex-direction: column;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.9), 0 0 30px rgba(0, 229, 117, 0.08);
            animation: modalFadeIn 0.2s ease-out;
        }}
        @keyframes modalFadeIn {{
            from {{ opacity: 0; transform: scale(0.96); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}
        .modal-header {{
            padding: 20px 24px;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .modal-title {{
            font-size: 1.25rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .modal-close-btn {{
            background: none;
            border: none;
            color: var(--text-muted);
            cursor: pointer;
            padding: 6px;
            border-radius: 6px;
            transition: all 0.15s;
        }}
        .modal-close-btn:hover {{
            color: #ffffff;
            background: var(--border);
        }}
        .modal-body {{
            padding: 24px;
            overflow-y: auto;
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 18px;
        }}
        .modal-footer {{
            padding: 16px 24px;
            border-top: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: flex-end;
            gap: 12px;
            background: rgba(9, 14, 19, 0.5);
            border-bottom-left-radius: var(--card-radius);
            border-bottom-right-radius: var(--card-radius);
        }}
        .form-row {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }}
        .form-row-3 {{
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 16px;
        }}
        .form-group {{
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}
        .form-label {{
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--text-main);
        }}
        .form-input, .form-textarea, .form-select {{
            background: var(--bg-base);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px 14px;
            color: #ffffff;
            font-family: inherit;
            font-size: 0.90rem;
            transition: border-color 0.15s, box-shadow 0.15s;
        }}
        .form-input:focus, .form-textarea:focus, .form-select:focus {{
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 2px var(--primary-glow);
        }}
        .cloudinary-upload-zone {{
            border: 2px dashed var(--border-highlight);
            border-radius: 10px;
            padding: 14px;
            display: flex;
            align-items: center;
            gap: 16px;
            background: rgba(7, 10, 14, 0.6);
            transition: border-color 0.2s;
        }}
        .cloudinary-upload-zone:hover {{
            border-color: var(--primary);
        }}
        .cloudinary-preview {{
            width: 72px;
            height: 72px;
            border-radius: 8px;
            object-fit: cover;
            border: 1px solid var(--border);
            background: var(--bg-base);
        }}
        .variant-box {{
            background: rgba(7, 10, 14, 0.8);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }}
        .variant-item {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 12px;
            display: grid;
            grid-template-columns: 1.2fr 1fr 1fr 1.5fr auto;
            gap: 10px;
            align-items: center;
        }}
        .btn-table-sm {{
            padding: 5px 10px;
            font-size: 0.76rem;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            transition: all 0.15s;
            border: 1px solid transparent;
        }}
        .btn-edit {{
            background: rgba(255, 255, 255, 0.08);
            color: #ffffff;
            border-color: var(--border);
        }}
        .btn-edit:hover {{
            background: rgba(255, 255, 255, 0.15);
            border-color: var(--text-muted);
        }}
        .btn-sync {{
            background: rgba(0, 229, 117, 0.12);
            color: var(--primary);
            border-color: rgba(0, 229, 117, 0.3);
        }}
        .btn-sync:hover {{
            background: rgba(0, 229, 117, 0.22);
            box-shadow: 0 0 8px var(--primary-glow);
        }}
        .btn-delete {{
            background: rgba(239, 68, 68, 0.12);
            color: var(--badge-danger-text);
            border-color: rgba(239, 68, 68, 0.3);
        }}
        .btn-delete:hover {{
            background: rgba(239, 68, 68, 0.22);
        }}
        .toast-box {{
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: var(--bg-card);
            border: 1px solid var(--primary);
            box-shadow: 0 10px 25px rgba(0,0,0,0.8), 0 0 15px var(--primary-glow);
            border-radius: 10px;
            padding: 14px 20px;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 12px;
            z-index: 2000;
            font-size: 0.90rem;
            transform: translateY(100px);
            opacity: 0;
            transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }}
        .toast-box.show {{
            transform: translateY(0);
            opacity: 1;
        }}
    </style>
</head>
<body>

    <!-- SIDEBAR DARKOSYNC -->
    <aside class="sidebar">
        <div class="brand" onclick="switchTab('dashboard')">
            <div class="brand-icon">
                <svg viewBox="0 0 24 24"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
            </div>
            <div class="brand-title">DARKOSYNC</div>
        </div>

        <ul class="nav-list">
            <li class="nav-item active" id="nav-dashboard">
                <a onclick="switchTab('dashboard')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>
                    <span>Inicio</span>
                </a>
            </li>
            <li class="nav-item" id="nav-simulator">
                <a onclick="switchTab('simulator')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4"/><line x1="8" y1="16" x2="8" y2="16"/><line x1="16" y1="16" x2="16" y2="16"/></svg>
                    <span>Control del bot</span>
                    <span class="nav-badge">LIVE</span>
                </a>
            </li>
            <li class="nav-item" id="nav-devices">
                <a onclick="switchTab('devices')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>
                    <span>Dispositivos IoT</span>
                </a>
            </li>
            <li class="nav-item" id="nav-sales">
                <a onclick="switchTab('sales')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>
                    <span>Ventas & QR</span>
                </a>
            </li>
            <li class="nav-item" id="nav-products">
                <a onclick="switchTab('products')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>
                    <span>Productos</span>
                </a>
            </li>
            <li class="nav-item" id="nav-alerts">
                <a onclick="switchTab('alerts')">
                    <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
                    <span>Alertas</span>
                    <span class="nav-badge" id="sidebar-alerts-badge">2</span>
                </a>
            </li>
        </ul>

        <div class="sidebar-footer">
            <div class="footer-tag">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="var(--primary)"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                <span>Un producto de DARKOSYNC</span>
            </div>
        </div>
    </aside>

    <!-- CONTENIDO PRINCIPAL -->
    <main class="main-content">
        <!-- TOPBAR -->
        <header class="topbar">
            <div class="header-title">
                <h1 id="tab-title">Resumen del negocio</h1>
                <p id="tab-subtitle">Conoce el rendimiento de tu negocio y el estado de tus tótems en tiempo real.</p>
            </div>
            <div class="top-controls">
                <button class="btn-primary" onclick="toggleTabs()" id="btn-toggle-view" style="padding: 8px 16px; font-size: 0.82rem;">
                    📡 Consola del Tótem ("El Bicho")
                </button>
                <button id="btn-audio-mute" onclick="toggleAudioMute()" style="background: rgba(255,255,255,0.06); border: 1px solid var(--border); color: #cbd5e1; border-radius: 8px; padding: 7px 12px; font-size: 0.78rem; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; transition: all 0.2s;" title="Silenciar / Activar audio del navegador (evita eco local)">
                    <span id="audio-mute-icon">🔊</span> <span id="audio-mute-label">Audio Web</span>
                </button>
                <div class="filter-pill">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
                    <span>Últimos 7 días</span>
                </div>
                <div class="admin-profile">
                    <div class="admin-avatar">AD</div>
                    <span class="admin-name">Admin</span>
                    <a href="/iot/logout" title="Cerrar Sesión" style="margin-left: 8px; color: #8496a7; display: flex; align-items: center; text-decoration: none; padding: 4px; border-radius: 6px; transition: color 0.2s;" onmouseover="this.style.color='#f87171'" onmouseout="this.style.color='#8496a7'">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>
                    </a>
                </div>
            </div>
        </header>

        <!-- VISTA 1: DASHBOARD EJECUTIVO -->
        <div id="view-dashboard" class="tab-content">
            <!-- FILA 1: CARDS KPI -->
            <section class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>
                        </div>
                        <span class="kpi-label">Ventas completadas</span>
                    </div>
                    <div class="kpi-value" id="kpi-ventas">342</div>
                    <div class="kpi-trend">
                        <span>↑ 12.5%</span>
                        <span class="kpi-trend-sub">vs. semana anterior</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
                        </div>
                        <span class="kpi-label">Mensajes promedio por venta</span>
                    </div>
                    <div class="kpi-value" id="kpi-mensajes">4,2</div>
                    <div class="kpi-trend">
                        <span>↓ 8.7%</span>
                        <span class="kpi-trend-sub">vs. semana anterior</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                        </div>
                        <span class="kpi-label">Conversión a compra</span>
                    </div>
                    <div class="kpi-value" id="kpi-conversion">18,6%</div>
                    <div class="kpi-trend">
                        <span>↑ 4.3%</span>
                        <span class="kpi-trend-sub">vs. semana anterior</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>
                        </div>
                        <span class="kpi-label">Tótems operativos</span>
                    </div>
                    <div class="kpi-value" id="kpi-totems">1/2</div>
                    <div class="kpi-trend">
                        <span>↑ 11.1%</span>
                        <span class="kpi-trend-sub">vs. semana anterior</span>
                    </div>
                </div>
            </section>

            <!-- FILA AFORO Y CONTEO DE PERSONAS (VISIÓN ARTIFICIAL) -->
            <section class="kpi-grid" style="margin-top: 16px;">
                <div class="kpi-card" style="border-left: 3px solid #00e575;">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap" style="color: #00e575;">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>
                        </div>
                        <span class="kpi-label">Entradas (Línea Virtual IN)</span>
                    </div>
                    <div class="kpi-value" id="kpi-people-in">0</div>
                    <div class="kpi-trend">
                        <span style="color:#00e575;">↓ Flujo Entrante</span>
                        <span class="kpi-trend-sub">Cámara de Visión</span>
                    </div>
                </div>

                <div class="kpi-card" style="border-left: 3px solid #f59e0b;">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap" style="color: #f59e0b;">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
                        </div>
                        <span class="kpi-label">Salidas (Línea Virtual OUT)</span>
                    </div>
                    <div class="kpi-value" id="kpi-people-out">0</div>
                    <div class="kpi-trend">
                        <span style="color:#f59e0b;">↑ Flujo Saliente</span>
                        <span class="kpi-trend-sub">Cámara de Visión</span>
                    </div>
                </div>

                <div class="kpi-card" style="border-left: 3px solid #38bdf8;">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap" style="color: #38bdf8;">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
                        </div>
                        <span class="kpi-label">Aforo Actual en Local</span>
                    </div>
                    <div class="kpi-value" id="kpi-people-occ">0</div>
                    <div class="kpi-trend">
                        <span style="color:#38bdf8;">👥 Clientes presentes</span>
                        <span class="kpi-trend-sub">Balance en tiempo real</span>
                    </div>
                </div>
            </section>

            <!-- FILA 2: INTELIGENCIA COMERCIAL -->
            <section class="mid-grid">
                <!-- EMBUDO -->
                <div class="section-card">
                    <div class="card-header">
                        <h2 class="card-title">Embudo conversacional</h2>
                        <span class="card-action" onclick="switchTab('simulator')">Ver en vivo &rarr;</span>
                    </div>
                    <div class="card-subtext">Del primer mensaje a la compra completada.</div>

                    <div class="funnel-list" id="funnel-container">
                        <div class="funnel-item">
                            <div class="funnel-meta">
                                <span class="funnel-label">💬 Conversaciones iniciadas</span>
                                <span class="funnel-counts"><strong id="funnel-c1">1.840</strong> 100%</span>
                            </div>
                            <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width: 100%;"></div></div>
                        </div>
                        <div class="funnel-item">
                            <div class="funnel-meta">
                                <span class="funnel-label">📦 Productos consultados</span>
                                <span class="funnel-counts"><strong id="funnel-c2">1.240</strong> 67.4%</span>
                            </div>
                            <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width: 67.4%;"></div></div>
                        </div>
                        <div class="funnel-item">
                            <div class="funnel-meta">
                                <span class="funnel-label">🖱️ Productos seleccionados</span>
                                <span class="funnel-counts"><strong id="funnel-c3">710</strong> 38.6%</span>
                            </div>
                            <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width: 38.6%;"></div></div>
                        </div>
                        <div class="funnel-item">
                            <div class="funnel-meta">
                                <span class="funnel-label">🛒 Ventas completadas</span>
                                <span class="funnel-counts"><strong id="funnel-c4">342</strong> 18.6%</span>
                            </div>
                            <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width: 18.6%;"></div></div>
                        </div>
                    </div>

                    <div class="info-footer">
                        <span>ⓘ Los eventos se calculan en tiempo real: una conversación puede incluir varias consultas y productos.</span>
                    </div>
                </div>

                <!-- PRODUCTOS TOP -->
                <div class="section-card">
                    <div class="card-header">
                        <h2 class="card-title">Productos más preguntados</h2>
                        <span class="card-action" onclick="switchTab('simulator')">Probar en IA &rarr;</span>
                    </div>
                    <div class="card-subtext">Catálogo con mayor interés en el tótem.</div>

                    <div class="top-products-list" id="top-products-container">
                        <div class="product-row">
                            <div class="product-rank">1</div>
                            <img class="product-thumb" src="/iot/product-image/funda-rigida-mate-5fvk?token={token}" alt="Funda Rígida Mate">
                            <div class="product-info">
                                <div class="product-name">Funda Rígida Mate</div>
                                <div class="product-queries">428 consultas &bull; Bs. 140.00</div>
                            </div>
                            <div class="product-share">18.5%</div>
                        </div>
                        <div class="product-row">
                            <div class="product-rank">2</div>
                            <img class="product-thumb" src="/iot/product-image/funda-de-silicona-ultrafina-l2kj?token={token}" alt="Audífonos Pro">
                            <div class="product-info">
                                <div class="product-name">Audífonos Inalámbricos Pro</div>
                                <div class="product-queries">316 consultas &bull; Bs. 220.00</div>
                            </div>
                            <div class="product-share">14.7%</div>
                        </div>
                        <div class="product-row">
                            <div class="product-rank">3</div>
                            <img class="product-thumb" src="/iot/product-image/funda-de-silicona-ultrafina-l2kj?token={token}" alt="Funda Silicona">
                            <div class="product-info">
                                <div class="product-name">Funda Silicona Ultrafina</div>
                                <div class="product-queries">245 consultas &bull; Bs. 120.00</div>
                            </div>
                            <div class="product-share">12.6%</div>
                        </div>
                    </div>

                    <div class="info-footer">
                        <span>ⓘ Incluye consultas únicas por producto. No cuenta repeticiones en la misma conversación.</span>
                    </div>
                </div>

                <!-- RENDIMIENTO DE VENTAS -->
                <div class="section-card">
                    <div class="card-header">
                        <h2 class="card-title">Rendimiento de ventas</h2>
                        <span class="card-action" onclick="switchTab('simulator')">Simular compra &rarr;</span>
                    </div>
                    <div class="card-subtext">Facturación acumulada (Últimos 7 días).</div>

                    <div class="revenue-total-row">
                        <div class="revenue-total" id="revenue-total-val">Bs. 8.420,50</div>
                    </div>
                    <div class="kpi-trend" style="margin-bottom: 8px;">
                        <span>↑ 12.5%</span>
                        <span class="kpi-trend-sub">vs. semana anterior</span>
                    </div>

                    <div class="chart-box">
                        <div class="chart-container">
                            <svg id="sales-chart-svg" class="sales-svg" viewBox="0 0 320 120" preserveAspectRatio="none">
                                <defs>
                                    <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="0%" stop-color="#00e575" stop-opacity="0.32" />
                                        <stop offset="100%" stop-color="#00e575" stop-opacity="0.00" />
                                    </linearGradient>
                                </defs>
                                <line x1="0" y1="20" x2="320" y2="20" stroke="#18232e" stroke-dasharray="3,3" />
                                <line x1="0" y1="60" x2="320" y2="60" stroke="#18232e" stroke-dasharray="3,3" />
                                <line x1="0" y1="100" x2="320" y2="100" stroke="#18232e" stroke-dasharray="3,3" />
                                <path d="M 10,95 Q 60,75 110,65 T 210,35 T 270,55 T 310,40 L 310,120 L 10,120 Z" fill="url(#areaGradient)" />
                                <path d="M 10,95 Q 60,75 110,65 T 210,35 T 270,55 T 310,40" fill="none" stroke="#00e575" stroke-width="2.5" />
                                <circle cx="10" cy="95" r="3.5" fill="#00e575" />
                                <circle cx="60" cy="78" r="3" fill="#00e575" />
                                <circle cx="110" cy="65" r="3" fill="#00e575" />
                                <circle cx="160" cy="50" r="3" fill="#00e575" />
                                <circle cx="210" cy="35" r="4.5" fill="#ffffff" stroke="#00e575" stroke-width="2" />
                                <circle cx="270" cy="55" r="3" fill="#00e575" />
                                <circle cx="310" cy="40" r="3.5" fill="#00e575" />
                            </svg>
                        </div>
                        <div id="chart-dates-row" style="display: flex; justify-content: space-between; font-size: 0.68rem; color: var(--text-sub); margin-top: 6px; font-family: 'JetBrains Mono', monospace;">
                            <span>1 abr</span><span>2 abr</span><span>3 abr</span><span>4 abr</span><span>5 abr</span><span>6 abr</span><span>7 abr</span>
                        </div>
                    </div>
                </div>
            </section>

            <!-- FILA 3: IOT HARDWARE & ALERTAS -->
            <section class="bottom-grid">
                <div class="section-card">
                    <div class="card-header">
                        <div style="display: flex; align-items: center; gap: 10px;">
                            <h2 class="card-title">Estado de dispositivos IoT</h2>
                            <span class="status-pill normal" id="totem-status-badge">&bull; En línea</span>
                        </div>
                        <span class="card-action" onclick="switchTab('simulator')">Ver pantalla 240x240 &rarr;</span>
                    </div>
                    <div class="card-subtext">Monitoreo del nodo físico ESP32-S3 y periféricos en tiempo real.</div>

                    <table class="iot-table">
                        <tbody id="iot-table-body">
                            <tr>
                                <td>
                                    <div class="iot-node-label">
                                        <span>🌡️</span>
                                        <span>Temperatura del ESP32</span>
                                    </div>
                                </td>
                                <td class="iot-node-val">38,4 °C</td>
                                <td style="text-align: right;"><span class="status-pill normal">Normal</span></td>
                            </tr>
                            <tr>
                                <td>
                                    <div class="iot-node-label">
                                        <span>📶</span>
                                        <span>Conexión Wi-Fi / Gateway</span>
                                    </div>
                                </td>
                                <td class="iot-node-val" id="iot-wifi">Conectado (-56 dBm)</td>
                                <td style="text-align: right;"><span class="status-pill normal">Activo</span></td>
                            </tr>
                            <tr>
                                <td>
                                    <div class="iot-node-label">
                                        <span>🖥️</span>
                                        <span>Pantalla ST7789 (240x240)</span>
                                    </div>
                                </td>
                                <td class="iot-node-val">Operativa (IPS SPI)</td>
                                <td style="text-align: right;"><span class="status-pill normal">Normal</span></td>
                            </tr>
                            <tr>
                                <td>
                                    <div class="iot-node-label">
                                        <span>🎙️</span>
                                        <span>Audio I2S (Mic & Parlante)</span>
                                    </div>
                                </td>
                                <td class="iot-node-val">16 kHz Mono DMA</td>
                                <td style="text-align: right;"><span class="status-pill normal">Normal</span></td>
                            </tr>
                            <tr>
                                <td>
                                    <div class="iot-node-label">
                                        <span>⚡</span>
                                        <span>Memoria RAM Heap Libre</span>
                                    </div>
                                </td>
                                <td class="iot-node-val">148 KB libres</td>
                                <td style="text-align: right;"><span class="status-pill normal">Normal</span></td>
                            </tr>
                        </tbody>
                    </table>
                    <div class="info-footer">
                        <span>ⓘ Telemetría reportada por el firmware Thin Client vía WebSocket (/ws/iot).</span>
                    </div>
                </div>

                <div class="section-card">
                    <div class="card-header">
                        <h2 class="card-title">Alertas recientes</h2>
                        <span class="card-action">Ver todas &rarr;</span>
                    </div>
                    <div class="card-subtext">Eventos operativos e incidencias de hardware.</div>

                    <div class="alerts-list" id="alerts-container">
                        <div class="alert-card">
                            <div class="alert-icon warn">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                            </div>
                            <div class="alert-body">
                                <div class="alert-title">Tótem #001 — Audio I2S</div>
                                <div class="alert-time">Pico de volumen detectado &bull; Hace 14 min</div>
                            </div>
                            <span class="alert-arrow">&rsaquo;</span>
                        </div>

                        <div class="alert-card">
                            <div class="alert-icon danger">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
                            </div>
                            <div class="alert-body">
                                <div class="alert-title">Tótem #002 — Dispositivo offline</div>
                                <div class="alert-time">Sin ping hace más de 10 min &bull; Sucursal Norte</div>
                            </div>
                            <span class="alert-arrow">&rsaquo;</span>
                        </div>
                    </div>

                    <div class="info-footer">
                        <span>ⓘ Las alertas se resuelven automáticamente cuando el nodo se sincroniza.</span>
                    </div>
                </div>
            </section>
        </div>

        <!-- VISTA 2: CONSOLA DE CONTROL DEL TÓTEM (SIMULADOR EN VERDE DARKOYSNC) -->
        <div id="view-simulator" class="tab-content" style="display: none;">
            <div class="sim-grid">
                <!-- COLUMNA IZQUIERDA: PANTALLA TFT 240x240 CON "EL BICHO" -->
                <div class="tft-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <strong style="font-size: 0.90rem;">Pantalla IPS (240x240)</strong>
                        <span id="sim-state-pill" class="status-pill normal">IDLE</span>
                    </div>

                    <div class="tft-screen">
                        <!-- IMAGEN DEL PRODUCTO O QR DEL BANCO -->
                        <img id="tft-preview-img" alt="Vista previa 240x240" />

                        <!-- OVERLAY DE PAGO CONFIRMADO -->
                        <div id="tft-paid-box" class="tft-paid-overlay">
                            <div class="paid-happy-eyes">
                                <div class="paid-happy-eye"></div>
                                <div class="paid-happy-eye"></div>
                            </div>
                            <div style="font-size: 2.0rem; line-height: 1; margin-bottom: 4px;">✔</div>
                            <div style="font-weight: 800; font-size: 0.98rem;">PAGO CONFIRMADO</div>
                            <div id="tft-paid-amount" style="font-size: 1.15rem; font-weight: 700; margin-top: 6px; color: #bbf7d0;">Bs. 140.00</div>
                            <div id="tft-paid-order" style="font-size: 0.70rem; margin-top: 4px; opacity: 0.9;">ORD-7158e33a</div>
                        </div>

                        <!-- CARA ANIMADA DE EL BICHO -->
                        <div id="tft-face-box" class="tft-face" data-state="IDLE">
                            <div class="robot-eyes">
                                <div class="robot-eye"></div>
                                <div class="robot-eye"></div>
                            </div>
                            <div class="robot-mouth"></div>
                            <div id="robot-face-label" class="robot-state-pill">EL BICHO: IDLE</div>
                        </div>
                    </div>

                    <small id="tft-caption" style="color: var(--text-muted); font-size: 0.75rem; text-align: center;">El Bicho en espera (IDLE)</small>
                    <button id="btn-back-face" class="back-face-btn" onclick="showRobotFace('IDLE', true)">
                        &larr; Volver a Cara del Robot ("El Bicho")
                    </button>
                </div>

                <!-- COLUMNA DERECHA: CONTROLES, VOZ Y HARDWARE -->
                <div class="controls-panel">
                    <!-- PASO 1: FLUJO REAL DE VENTA IA + VOZ + QR + PAGO -->
                    <div class="sim-box">
                        <div class="sim-box-title">
                            <strong>Flujo Real de Venta (Donnie IA &rarr; QR Bancario BNB &rarr; Pago)</strong>
                            <span id="token-usage-badge" class="status-pill normal" style="font-family: 'JetBrains Mono', monospace;">Tokens: —</span>
                        </div>
                        <p style="font-size: 0.81rem; color: var(--text-muted); margin-bottom: 12px;">
                            Hablá con Donnie para ver el producto en la pantalla 240×240, generar el QR real del BNB y registrar el pedido en base de datos.
                        </p>
                        <div class="chip-group">
                            <span style="font-size: 0.74rem; color: var(--text-sub);">Ejemplos rápidos:</span>
                            <span class="chip-tag" onclick="setQuickPrompt('Hola Donnie, ¿qué laptops o tarjetas gráficas tienes disponibles?')">
                                1. Consultar catálogo
                            </span>
                            <span class="chip-tag" onclick="setQuickPrompt('Quiero comprar la Laptop ASUS ROG Zephyrus G14')">
                                2. Comprar y generar QR
                            </span>
                        </div>
                        <div class="input-group" style="display: flex; gap: 8px; flex-wrap: wrap;">
                            <input
                                id="voice-text-input"
                                class="darko-input"
                                type="text"
                                value="Quiero comprar la Laptop ASUS ROG Zephyrus G14"
                                placeholder="Escribe o habla lo que le dirías a Donnie..."
                                style="flex: 1 1 260px;"
                                onkeydown="if(event.key==='Enter') sendVoiceTurn()"
                            />
                            <button id="btn-main-talk" class="btn-primary" onclick="sendVoiceTurn()">
                                🎙️ Hablar con Donnie
                            </button>
                            <button id="btn-mic" class="btn-primary" onclick="toggleSpeechRecording()" style="background: #0f172a; border-color: #334155;">
                                🎤 Dictar por Micrófono
                            </button>
                            <button class="btn-pay" onclick="confirmRealPayment()">
                                ✔ Confirmar Pago QR
                            </button>
                        </div>
                    </div>

                    <!-- PASO 2: BYOK -->
                    <div class="sim-box">
                        <div class="sim-box-title">
                            <strong>Configuración de Modelo & BYOK (Opcional)</strong>
                            <span id="byok-status" class="status-pill normal">Llave del Servidor (.env)</span>
                        </div>
                        <div class="input-group">
                            <select id="byok-provider" class="darko-select">
                                <option value="gemini">Google Gemini (3.1 Flash Lite / 3.5)</option>
                                <option value="deepseek">DeepSeek Chat</option>
                                <option value="elevenlabs">ElevenLabs TTS (sk_...)</option>
                            </select>
                            <input
                                id="byok-key-input"
                                class="darko-input"
                                type="password"
                                placeholder="Pega tu API Key de Gemini, DeepSeek o ElevenLabs..."
                            />
                            <button class="btn-secondary" onclick="saveByokConfig()">Guardar</button>
                            <button class="btn-secondary" onclick="clearByokConfig()">Restaurar Default</button>
                        </div>
                    </div>

                    <!-- PASO 3: BOTONERA DE DIAGNÓSTICO DE HARDWARE -->
                    <div class="sim-box">
                        <div class="sim-box-title">
                            <strong>Diagnóstico de Hardware ESP32 (0 Tokens IA)</strong>
                            <span class="status-pill normal">Prueba Directa</span>
                        </div>
                        <div class="hw-grid">
                            <button class="hw-btn" onclick="trigger('idle')">
                                👁️ Estado: IDLE
                                <small>Ojos parpadeando</small>
                            </button>
                            <button class="hw-btn" onclick="trigger('listening')">
                                👂 Estado: LISTENING
                                <small>Micrófono activo</small>
                            </button>
                            <button class="hw-btn" onclick="trigger('thinking')">
                                🤔 Estado: THINKING
                                <small>Ojos ámbar pensando</small>
                            </button>
                            <button class="hw-btn" onclick="trigger('speaking')">
                                🗣️ SPEAKING + Audio
                                <small>Boca + onda 16kHz</small>
                            </button>
                            <button class="hw-btn" onclick="trigger('product')">
                                📦 Mostrar Producto Demo
                                <small>JPEG 240x240</small>
                            </button>
                            <button class="hw-btn" onclick="trigger('qr')">
                                💳 Mostrar QR BNB Demo
                                <small>Orden ORD-SIM-001</small>
                            </button>
                        </div>
                    </div>

                    <!-- CONSOLA DE LOGS WEBSOCKET -->
                    <div class="sim-box" style="margin-bottom: 0;">
                        <div class="sim-box-title">
                            <strong>Consola WebSocket en Vivo (/ws/iot)</strong>
                            <span id="ws-badge" class="status-pill normal">Conectando...</span>
                        </div>
                        <div class="log-panel" id="log"></div>
                    </div>
                </div>
            </div>
        </div>

        <!-- VISTA 3: FLOTA DE DISPOSITIVOS IOT -->
        <div id="view-devices" class="tab-content" style="display: none;">
            <!-- KPIS DE FLOTA -->
            <section class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="9" cy="9" r="1.5"/><circle cx="15" cy="9" r="1.5"/><path d="M8 15h8"/></svg>
                        </div>
                        <span class="kpi-label">Tótems Físicos Conectados</span>
                    </div>
                    <div class="kpi-value" id="dev-kpi-active">0</div>
                    <div class="kpi-trend">
                        <span id="dev-kpi-active-status">• Standby</span>
                        <span class="kpi-trend-sub">enlace WebSocket activo</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
                        </div>
                        <span class="kpi-label">Monitores Web Activos</span>
                    </div>
                    <div class="kpi-value" id="dev-kpi-monitors">1</div>
                    <div class="kpi-trend">
                        <span>En vivo</span>
                        <span class="kpi-trend-sub">emuladores 240x240</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>
                        </div>
                        <span class="kpi-label">Gateway IoT URL</span>
                    </div>
                    <div class="kpi-value" style="font-size: 1.10rem; font-family: 'JetBrains Mono', monospace; word-break: break-all;">wss://bot.darkosync.com/ws/iot</div>
                    <div class="kpi-trend">
                        <span>SSL / WSS</span>
                        <span class="kpi-trend-sub">Cloudflare Tunnel</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
                        </div>
                        <span class="kpi-label">Protocolo de Transporte</span>
                    </div>
                    <div class="kpi-value" style="font-size: 1.30rem;">JSON + PCM 16k</div>
                    <div class="kpi-trend">
                        <span>DMA Duplex</span>
                        <span class="kpi-trend-sub">Latencia ultrabaja &lt;150ms</span>
                    </div>
                </div>
            </section>

            <!-- GRID DE TARJETAS DE DISPOSITIVOS -->
            <div class="table-card">
                <div class="card-header">
                    <div>
                        <h2 class="card-title">Dispositivos y Nodos en el Sistema</h2>
                        <div class="card-subtext" style="margin-bottom: 0;">Lista en tiempo real de placas ESP32-S3 y terminales web conectados al broker WebSocket.</div>
                    </div>
                    <button class="btn-primary" onclick="switchTab('simulator')" style="padding: 8px 14px; font-size: 0.80rem;">
                        ⚡ Abrir Consola Interactiva
                    </button>
                </div>
                <div class="device-grid" id="devices-cards-container" style="margin-top: 18px;">
                    <!-- Insertado dinámicamente por JS -->
                </div>
            </div>

            <!-- ARQUITECTURA DE HARDWARE Y PINOUT -->
            <div class="arch-card">
                <div class="card-header">
                    <h2 class="card-title">Especificación Técnica & Pinout Oficial ESP32-S3</h2>
                    <span class="status-pill normal">Thin Client v2.0</span>
                </div>
                <p class="card-subtext">Configuración de hardware estándar DarkoSync para los tótems autónomos de venta.</p>
                <div class="arch-grid">
                    <div class="arch-item">
                        <h4>🖥️ Pantalla IPS ST7789 (240x240)</h4>
                        <ul>
                            <li><strong>Interfaz:</strong> SPI a 40 MHz con DMA por hardware.</li>
                            <li><strong>Pines:</strong> MOSI (GPIO 11), SCLK (GPIO 12), CS (GPIO 10), DC (GPIO 9), RST (GPIO 14), BL (GPIO 13).</li>
                            <li><strong>Formato:</strong> Baseline JPEG RGB565 / RGB888.</li>
                        </ul>
                    </div>
                    <div class="arch-item">
                        <h4>🎙️ Micrófono I2S (INMP441)</h4>
                        <ul>
                            <li><strong>Interfaz:</strong> I2S RX (DMA Canal 0).</li>
                            <li><strong>Pines:</strong> SCK/BCLK (GPIO 4), WS/LRCK (GPIO 5), SD (GPIO 6).</li>
                            <li><strong>Muestreo:</strong> 16.000 Hz, 16-bit Mono Little-Endian.</li>
                        </ul>
                    </div>
                    <div class="arch-item">
                        <h4>🔊 Amplificador I2S (MAX98357A)</h4>
                        <ul>
                            <li><strong>Interfaz:</strong> I2S TX (DMA Canal 1).</li>
                            <li><strong>Pines:</strong> BCLK (GPIO 15), LRC (GPIO 16), DIN (GPIO 7).</li>
                            <li><strong>Potencia:</strong> 3.2W Clase D con filtro de corte.</li>
                        </ul>
                    </div>
                    <div class="arch-item">
                        <h4>📡 Red & Seguridad</h4>
                        <ul>
                            <li><strong>Conexión:</strong> Wi-Fi 2.4 GHz WPA2/WPA3.</li>
                            <li><strong>Autenticación:</strong> Header <code>X-Device-Token</code> o query <code>?token=...</code>.</li>
                            <li><strong>Keep-alive:</strong> Ping/Pong cada 15 segundos.</li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>

        <!-- VISTA 4: VENTAS & LIBRO DE ÓRDENES QR -->
        <div id="view-sales" class="tab-content" style="display: none;">
            <section class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>
                        </div>
                        <span class="kpi-label">Total Recaudado</span>
                    </div>
                    <div class="kpi-value" id="sales-kpi-total">Bs. 0,00</div>
                    <div class="kpi-trend">
                        <span>Confirmado</span>
                        <span class="kpi-trend-sub">pagos en ecommerce_db</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
                        </div>
                        <span class="kpi-label">Órdenes Pagadas</span>
                    </div>
                    <div class="kpi-value" id="sales-kpi-paid">0</div>
                    <div class="kpi-trend">
                        <span>100% verificado</span>
                        <span class="kpi-trend-sub">vía BNB QR Simple</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                        </div>
                        <span class="kpi-label">Órdenes en Espera</span>
                    </div>
                    <div class="kpi-value" id="sales-kpi-pending">0</div>
                    <div class="kpi-trend">
                        <span style="color: var(--badge-warn-text);">Pendiente de pago</span>
                        <span class="kpi-trend-sub">esperando webhook bancario</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
                        </div>
                        <span class="kpi-label">Ticket Promedio</span>
                    </div>
                    <div class="kpi-value" id="sales-kpi-avg">Bs. 0.00</div>
                    <div class="kpi-trend">
                        <span>BNB QR Simple</span>
                        <span class="kpi-trend-sub">por orden pagada</span>
                    </div>
                </div>
            </section>

            <div class="table-card">
                <div class="table-toolbar">
                    <div>
                        <h2 class="card-title">Libro de Órdenes & Transacciones Reales</h2>
                        <div class="card-subtext" style="margin-bottom: 0;">Registro histórico de las órdenes con comprobantes BNB QR y clientes de WhatsApp.</div>
                    </div>
                    <div style="display: flex; gap: 12px; align-items: center; flex-wrap: wrap;">
                        <div style="display: flex; gap: 6px; align-items: center;">
                            <button class="chip-tag active" id="order-filter-all" onclick="setOrderFilter('all')">Todas</button>
                            <button class="chip-tag" id="order-filter-paid" onclick="setOrderFilter('paid')">✔ Pagadas</button>
                            <button class="chip-tag" id="order-filter-pending" onclick="setOrderFilter('pending')">⏳ Pendientes</button>
                            <button class="chip-tag" id="order-filter-cancelled" onclick="setOrderFilter('cancelled')">❌ Canceladas</button>
                        </div>
                        <div class="search-input-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                            <input type="text" id="sales-search-input" placeholder="Buscar por ID, UUID, cliente o voucher..." onkeyup="filterSalesTable()" />
                        </div>
                    </div>
                </div>

                <table class="darko-table">
                    <thead>
                        <tr>
                            <th style="width: 100px;">ID / UUID</th>
                            <th>Fecha y Hora</th>
                            <th>Cliente (WhatsApp / Tótem)</th>
                            <th>Productos / Resumen</th>
                            <th>Método & Comprobante</th>
                            <th>Estado</th>
                            <th style="text-align: right;">Total (Bs.)</th>
                            <th style="text-align: center; min-width: 190px;">Acciones</th>
                        </tr>
                    </thead>
                    <tbody id="sales-table-body">
                        <!-- Llenado dinámico por JS -->
                    </tbody>
                </table>
            </div>
        </div>

        <!-- VISTA 5: CATÁLOGO DE PRODUCTOS & SINCRONIZACIÓN RAG -->
        <div id="view-products" class="tab-content" style="display: none;">
            <section class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>
                        </div>
                        <span class="kpi-label">Total en Catálogo</span>
                    </div>
                    <div class="kpi-value" id="prod-kpi-total">15</div>
                    <div class="kpi-trend">
                        <span>ecommerce_db</span>
                        <span class="kpi-trend-sub">productos registrados</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
                        </div>
                        <span class="kpi-label">Sincronizados en RAG</span>
                    </div>
                    <div class="kpi-value" id="prod-kpi-rag">15/15</div>
                    <div class="kpi-trend">
                        <span>100% Vectorizados</span>
                        <span class="kpi-trend-sub">bot_rag_db.product_embeddings</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                        </div>
                        <span class="kpi-label">Imágenes Cloudinary</span>
                    </div>
                    <div class="kpi-value" id="prod-kpi-images">15</div>
                    <div class="kpi-trend">
                        <span>240x240 ST7789</span>
                        <span class="kpi-trend-sub">Auto-crop & Banner</span>
                    </div>
                </div>

                <div class="kpi-card">
                    <div class="kpi-top">
                        <div class="kpi-icon-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M16 12l-4-4-4 4M12 16V8"/></svg>
                        </div>
                        <span class="kpi-label">Sincronización RAG</span>
                    </div>
                    <div class="kpi-value" style="font-size: 1.30rem;">Automática</div>
                    <div class="kpi-trend">
                        <span>ProductObserver</span>
                        <span class="kpi-trend-sub">SyncProductWithRAGJob</span>
                    </div>
                </div>
            </section>

            <div class="table-card">
                <div class="table-toolbar">
                    <div>
                        <h2 class="card-title">Catálogo Completo & Base de Conocimiento</h2>
                        <div class="card-subtext" style="margin-bottom: 0;">Productos disponibles para venta por voz, pantalla TFT ST7789 y consultas neuronales RAG.</div>
                    </div>
                    <div style="display: flex; gap: 12px; align-items: center;">
                        <div class="search-input-wrap">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                            <input type="text" id="catalog-search-input" placeholder="Buscar por nombre, slug, categoría o marca..." onkeyup="filterCatalogTable()" />
                        </div>
                        <button class="btn btn-primary" onclick="openProductEditor('new')" style="display: inline-flex; align-items: center; gap: 8px; padding: 9px 18px; font-weight: 700; white-space: nowrap; border-radius: 8px; cursor: pointer;">
                            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
                            Nuevo Producto
                        </button>
                    </div>
                </div>

                <table class="darko-table">
                    <thead>
                        <tr>
                            <th style="width: 54px;">Foto</th>
                            <th>Nombre & Marca</th>
                            <th>Categoría</th>
                            <th>Precio Base</th>
                            <th>Variantes & Stock</th>
                            <th>Base de Conocimiento RAG</th>
                            <th style="text-align: center; min-width: 220px;">Acciones & Tótem</th>
                        </tr>
                    </thead>
                    <tbody id="catalog-table-body">
                        <!-- Llenado dinámico por JS -->
                    </tbody>
                </table>
            </div>
        </div>

        <!-- VISTA 6: EDITOR DEDICADO DE PRODUCTO & SINCRONIZACIÓN RAG -->
        <div id="view-product-edit" class="tab-content" style="display: none;">
            <!-- BARRA DE ACCIÓN Y BREADCRUMB SUPERIOR -->
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid var(--border); flex-wrap: wrap; gap: 14px;">
                <div style="display: flex; align-items: center; gap: 14px;">
                    <button type="button" class="btn btn-secondary" onclick="switchTab('products')" style="display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; font-weight: 600; font-size: 0.85rem; border-radius: 8px; cursor: pointer;">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="15 18 9 12 15 6"></polyline></svg>
                        Volver al Catálogo
                    </button>
                    <div style="display: flex; align-items: center; gap: 8px; font-size: 0.88rem; color: var(--text-sub);">
                        <span onclick="switchTab('products')" style="cursor: pointer; text-decoration: underline;">Catálogo</span>
                        <span>/</span>
                        <span id="editor-breadcrumb-label" style="color: var(--primary); font-weight: 700;">Editar Producto</span>
                    </div>
                </div>
                <div style="display: flex; gap: 12px; align-items: center;">
                    <button type="button" class="btn btn-secondary" onclick="switchTab('products')" style="padding: 9px 18px; font-size: 0.85rem;">Descartar</button>
                    <button type="button" id="btn-save-product-top" class="btn btn-primary" onclick="document.getElementById('product-editor-form').requestSubmit()" style="display: inline-flex; align-items: center; gap: 8px; padding: 9px 20px; font-weight: 700; font-size: 0.85rem; cursor: pointer;">
                        <span class="save-spinner" style="display: none;">⏳</span>
                        <span class="save-btn-label">💾 Guardar Cambios & Sincronizar RAG</span>
                    </button>
                </div>
            </div>

            <!-- FORMULARIO DEL EDITOR DEDICADO -->
            <form id="product-editor-form" onsubmit="handleProductEditorSubmit(event)">
                <input type="hidden" id="prod-edit-id" value="" />
                
                <div class="product-editor-grid">
                    <!-- COLUMNA IZQUIERDA (65%): DATOS COMERCIALES Y MATRIZ DE VARIANTES -->
                    <div style="display: flex; flex-direction: column; gap: 24px;">
                        <!-- CARD 1: INFORMACIÓN GENERAL -->
                        <div class="editor-card">
                            <div class="editor-card-header">
                                <div>
                                    <div class="editor-card-title">
                                        <span>📦</span>
                                        <span>Información Comercial y Catálogo</span>
                                    </div>
                                    <div class="editor-card-desc">Atributos principales del producto almacenados en ecommerce_db.</div>
                                </div>
                                <span class="badge-rag-synced" id="editor-status-pill">Modo Edición</span>
                            </div>

                            <!-- NOMBRE Y SLUG -->
                            <div class="form-row">
                                <div class="form-group">
                                    <label class="form-label">Nombre del Producto *</label>
                                    <input type="text" id="prod-edit-nombre" class="form-input" placeholder="Ej: Funda Silicona Ultrafina" required oninput="handleEditorNameInput(this.value)" />
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Slug URL (Auto-generado / Permanente)</label>
                                    <input type="text" id="prod-edit-slug" class="form-input" placeholder="ej: funda-silicona-ultrafina" style="font-family: 'JetBrains Mono', monospace;" />
                                </div>
                            </div>

                            <!-- PRECIO, CATEGORÍA, MARCA -->
                            <div class="form-row-3">
                                <div class="form-group">
                                    <label class="form-label">Precio Base (Bs.) *</label>
                                    <input type="number" step="0.01" id="prod-edit-precio" class="form-input" placeholder="120.00" required style="font-weight: 700; color: var(--primary);" />
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Categoría</label>
                                    <input type="text" id="prod-edit-categoria" class="form-input" placeholder="Fundas, Protectores..." value="General" />
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Marca</label>
                                    <input type="text" id="prod-edit-marca" class="form-input" placeholder="Spigen, Apple..." />
                                </div>
                            </div>

                            <!-- DESCRIPCIÓN RAG -->
                            <div class="form-group">
                                <label class="form-label" style="display: flex; justify-content: space-between;">
                                    <span>Descripción Comercial & Base de Conocimiento RAG</span>
                                    <span style="font-size: 0.72rem; color: var(--primary);">Semántica para Voz y Chat</span>
                                </label>
                                <textarea id="prod-edit-descripcion" class="form-textarea" rows="4" placeholder="Describe a fondo características, compatibilidad, materiales y ventajas persuasivas que usará el bot de IA..." style="line-height: 1.5; font-size: 0.88rem;"></textarea>
                                <div style="font-size: 0.75rem; color: var(--text-sub);">
                                    💡 <em>Esta descripción es el contexto directo que el motor de embeddings analiza para responder dudas de clientes y realizar ventas cruzadas (cross-selling).</em>
                                </div>
                            </div>
                        </div>

                        <!-- CARD 2: MATRIZ DE VARIANTES Y STOCK -->
                        <div class="editor-card">
                            <div class="editor-card-header">
                                <div>
                                    <div class="editor-card-title">
                                        <span>🧬</span>
                                        <span>Matriz de Variantes & Control de Stock</span>
                                    </div>
                                    <div class="editor-card-desc">Gestiona combinaciones de tallas, colores o modelos con su respectivo inventario.</div>
                                </div>
                                <button type="button" id="btn-add-variant-edit" class="btn btn-secondary" onclick="addEditorVariantRow()" style="display: none; padding: 6px 14px; font-size: 0.80rem;">
                                    + Agregar Variante
                                </button>
                            </div>

                            <div>
                                <label style="display: flex; align-items: center; gap: 10px; cursor: pointer; font-size: 0.90rem; font-weight: 700; color: #ffffff; margin-bottom: 14px;">
                                    <input type="checkbox" id="prod-edit-has-variants" onchange="toggleEditorVariantsSection(this.checked)" style="accent-color: var(--primary); width: 18px; height: 18px;" />
                                    Este producto cuenta con múltiples variantes (Tallas, Colores, Modelos)
                                </label>

                                <div id="variants-edit-section-wrap" class="variant-box" style="display: none;">
                                    <div style="font-size: 0.78rem; color: var(--text-sub); display: flex; justify-content: space-between; align-items: center;">
                                        <span>Define el inventario específico por variante. El precio de variante sobrescribe el base si se especifica.</span>
                                        <span id="variants-count-badge" style="font-family: 'JetBrains Mono', monospace; color: var(--primary);">0 variantes</span>
                                    </div>
                                    <div id="variants-edit-list" style="display: flex; flex-direction: column; gap: 10px;">
                                        <!-- Filas de variantes dinámicas -->
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- COLUMNA DERECHA (35%): FOTO OFICIAL CLOUDINARY Y BASE DE CONOCIMIENTO RAG -->
                    <div style="display: flex; flex-direction: column; gap: 24px;">
                        <!-- CARD 3: FOTOGRAFÍA CLOUDINARY (ST7789 TFT) -->
                        <div class="editor-card">
                            <div class="editor-card-header">
                                <div>
                                    <div class="editor-card-title">
                                        <span>🖥️</span>
                                        <span>Pantalla ST7789 & Cloudinary</span>
                                    </div>
                                    <div class="editor-card-desc">Resolución nativa 240×240 px para el tótem "El Bicho".</div>
                                </div>
                            </div>

                            <!-- PREVIEW REAL ST7789 -->
                            <div class="st7789-preview-box">
                                <img id="prod-edit-img-preview" src="/iot/product-image/catalogo-general?token={token}" alt="Preview ST7789" />
                                <div class="st7789-screen-tag">ST7789 240x240</div>
                            </div>

                            <div style="display: flex; flex-direction: column; gap: 12px;">
                                <div style="display: flex; gap: 10px; align-items: center;">
                                    <input type="file" id="prod-edit-file-input" accept="image/*" style="display: none;" onchange="uploadEditorImageToCloudinary(this)" />
                                    <button type="button" class="btn btn-secondary" onclick="document.getElementById('prod-edit-file-input').click()" style="padding: 8px 14px; font-size: 0.82rem; flex: 1; justify-content: center;">
                                        ☁️ Subir Foto a Cloudinary
                                    </button>
                                    <button type="button" class="btn btn-table-action" onclick="testCurrentEditorProductOnTotem()" title="Proyectar de inmediato en el tótem" style="padding: 8px 12px; font-size: 0.82rem;">
                                        🖥️ Probar en Tótem
                                    </button>
                                </div>
                                <span id="prod-edit-upload-status" style="font-size: 0.75rem; color: var(--text-sub); text-align: center;">Preset unsigned: gymcontrol_unsigned</span>

                                <div class="form-group">
                                    <label class="form-label" style="font-size: 0.75rem;">URL de Imagen Directa (Cloudinary CDN)</label>
                                    <input type="url" id="prod-edit-image-url" class="form-input" placeholder="https://res.cloudinary.com/dikmdnsxy/..." style="font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;" oninput="document.getElementById('prod-edit-img-preview').src = this.value || '/iot/product-image/catalogo-general?token={token}'" />
                                </div>
                            </div>
                        </div>

                        <!-- CARD 4: BASE DE CONOCIMIENTO RAG -->
                        <div class="editor-card">
                            <div class="editor-card-header">
                                <div>
                                    <div class="editor-card-title">
                                        <span>🧠</span>
                                        <span>Vectores & RAG Triple Candado</span>
                                    </div>
                                    <div class="editor-card-desc">Indexación semántica en bot_rag_db.product_embeddings.</div>
                                </div>
                            </div>

                            <div style="display: flex; flex-direction: column; gap: 12px;">
                                <div style="display: flex; justify-content: space-between; align-items: center; background: #06090d; padding: 12px; border-radius: 8px; border: 1px solid var(--border);">
                                    <span style="font-size: 0.80rem; color: var(--text-muted);">Estado Semántico:</span>
                                    <span id="prod-edit-rag-badge" class="badge-rag-synced">✔ Vectorizado</span>
                                </div>

                                <div style="font-size: 0.78rem; color: var(--text-sub); line-height: 1.45;">
                                    <strong>Modelo:</strong> <code style="color: var(--primary);">paraphrase-multilingual-MiniLM-L12-v2</code><br>
                                    <strong>Dimensiones:</strong> 384 flotantes (Index HNSW pgvector)<br>
                                    <strong>Sincronización:</strong> Automática con cada guardado.
                                </div>

                                <button type="button" id="btn-sync-rag-editor" class="btn btn-secondary" onclick="syncEditorProductRAG()" style="padding: 8px 14px; font-size: 0.80rem; justify-content: center;">
                                    🔄 Forzar Sincronización RAG Ahora
                                </button>
                            </div>
                        </div>

                        <!-- ACCIÓN FINAL ABAJO -->
                        <div style="display: flex; gap: 12px; justify-content: flex-end; margin-top: 6px;">
                            <button type="button" class="btn btn-secondary" onclick="switchTab('products')" style="padding: 10px 18px; font-size: 0.88rem;">Cancelar</button>
                            <button type="submit" id="btn-save-product-bottom" class="btn btn-primary" style="display: inline-flex; align-items: center; gap: 8px; padding: 10px 22px; font-weight: 700; font-size: 0.88rem; cursor: pointer;">
                                <span class="save-spinner" style="display: none;">⏳</span>
                                <span class="save-btn-label">Guardar Producto & Sincronizar RAG</span>
                            </button>
                        </div>
                    </div>
                </div>
            </form>
        </div>

        <!-- MODAL DETALLE DE ORDEN & CLIENTE WHATSAPP -->
        <div id="order-detail-modal" class="modal-backdrop">
            <div class="modal-card" style="max-width: 740px;">
                <div class="modal-header">
                    <div class="modal-title">
                        <span>🧾</span>
                        <span id="detail-modal-title">Detalle de Orden #</span>
                    </div>
                    <button type="button" class="modal-close-btn" onclick="closeOrderDetailModal()">
                        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                    </button>
                </div>
                <div class="modal-body" id="detail-modal-body" style="gap: 16px;">
                    <!-- Llenado dinámico por JS -->
                </div>
                <div class="modal-footer" id="detail-modal-footer">
                    <!-- Botones de acción dinámicos -->
                </div>
            </div>
        </div>

        <!-- MODAL PREVISUALIZACIÓN QR BANCARIO BNB -->
        <div id="order-qr-modal" class="modal-backdrop">
            <div class="modal-card" style="max-width: 440px; text-align: center;">
                <div class="modal-header">
                    <div class="modal-title">
                        <span>💳</span>
                        <span id="qr-modal-title">Código QR BNB Simple</span>
                    </div>
                    <button type="button" class="modal-close-btn" onclick="closeOrderQrModal()">
                        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                    </button>
                </div>
                <div class="modal-body" style="align-items: center; gap: 14px; padding: 24px;">
                    <div style="background: #ffffff; padding: 12px; border-radius: 12px; display: inline-block; box-shadow: 0 4px 20px rgba(0,0,0,0.5);">
                        <img id="qr-modal-img" src="" alt="QR BNB" style="width: 240px; height: 240px; display: block; object-fit: contain;" />
                    </div>
                    <div style="font-size: 1.5rem; font-weight: 800; color: var(--primary);" id="qr-modal-amount">Bs. 0.00</div>
                    <div style="font-size: 0.76rem; color: var(--text-muted); font-family: 'JetBrains Mono', monospace;" id="qr-modal-ref">Ref: ...</div>
                    <div id="qr-modal-badge" style="margin-top: 4px;"></div>
                </div>
                <div class="modal-footer" style="justify-content: center; gap: 10px;">
                    <button type="button" class="btn btn-secondary" onclick="closeOrderQrModal()">Cerrar</button>
                    <button type="button" class="btn btn-primary" id="btn-project-qr-totem" onclick="projectActiveQrOnTotem()">
                        🖥️ Proyectar en Tótem
                    </button>
                </div>
            </div>
        </div>

        <!-- VISTA 6: AUDITORÍA & ALERTAS OPERATIVAS -->
        <div id="view-alerts" class="tab-content" style="display: none;">
            <div class="table-card">
                <div class="card-header">
                    <div>
                        <h2 class="card-title">Centro de Alertas & Auditoría de Operaciones</h2>
                        <div class="card-subtext" style="margin-bottom: 0;">Historial de eventos de hardware, conectividad, transacciones y sincronización vectorial.</div>
                    </div>
                    <span class="status-pill normal" id="alerts-count-pill">2 Eventos</span>
                </div>

                <div class="alerts-list" id="full-alerts-list" style="margin-top: 18px;">
                    <!-- Llenado dinámico por JS -->
                </div>
            </div>
        </div>
    </main>

    <!-- SCRIPT UNIFICADO: MÉTRICAS, WEBSOCKET, AUDIO PCM Y SIMULADOR -->
    <script>
        const TOKEN = {token_json};
        let ws = null;
        let audioCtx = null;
        let nextAudioTime = 0;
        let visualOverlayLocked = false;

        const voiceInputEl = document.getElementById('voice-text-input');
        const tokenBadgeEl = document.getElementById('token-usage-badge');
        const previewImgEl = document.getElementById('tft-preview-img');
        const paidBoxEl = document.getElementById('tft-paid-box');
        const paidAmountEl = document.getElementById('tft-paid-amount');
        const paidOrderEl = document.getElementById('tft-paid-order');
        const faceBoxEl = document.getElementById('tft-face-box');
        const faceLabelEl = document.getElementById('robot-face-label');
        const simStatePillEl = document.getElementById('sim-state-pill');
        const backFaceBtnEl = document.getElementById('btn-back-face');
        const captionEl = document.getElementById('tft-caption');
        const logEl = document.getElementById('log');
        const wsBadgeEl = document.getElementById('ws-badge');
        const byokProviderEl = document.getElementById('byok-provider');
        const byokKeyInputEl = document.getElementById('byok-key-input');
        const byokStatusEl = document.getElementById('byok-status');

        let lastMetricsData = null;

        const tabConfigs = {{
            dashboard: {{
                title: 'Resumen del negocio',
                subtitle: 'Conoce el rendimiento de tu negocio y el estado de tus tótems en tiempo real.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }},
            simulator: {{
                title: 'Control del Bot & Tótem Físico',
                subtitle: 'Prueba en vivo la cara del robot ("El Bicho"), conversación IA, QR bancario BNB y hardware ESP32.',
                toggleBtn: '📊 Ver Métricas Ejecutivas'
            }},
            devices: {{
                title: 'Flota de Dispositivos IoT',
                subtitle: 'Monitoreo en vivo de tótems ESP32-S3, telemetría de hardware, Wi-Fi y periféricos.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }},
            sales: {{
                title: 'Registro Transaccional de Ventas & QR',
                subtitle: 'Historial completo de órdenes generadas por el bot y confirmadas por pasarela BNB QR.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }},
            products: {{
                title: 'Catálogo de Productos & Sincronización RAG',
                subtitle: 'Gestión de productos, imágenes en Cloudinary y vectores de conocimiento para la IA.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }},
            'product-edit': {{
                title: 'Editor de Catálogo & Sincronización RAG',
                subtitle: 'Configuración detallada de producto, variantes e indexación en bot_rag_db.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }},
            alerts: {{
                title: 'Centro de Alertas & Auditoría Operativa',
                subtitle: 'Eventos de red, transacciones en espera y diagnóstico del sistema.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }}
        }};

        function switchTab(tabName) {{
            const allTabs = ['dashboard', 'simulator', 'devices', 'sales', 'products', 'product-edit', 'alerts'];
            const targetTab = allTabs.includes(tabName) ? tabName : 'dashboard';

            allTabs.forEach(t => {{
                const viewEl = document.getElementById('view-' + t);
                const navEl = document.getElementById('nav-' + t);
                if (viewEl) viewEl.style.display = (t === targetTab) ? 'block' : 'none';
                if (navEl) {{
                    if (targetTab === 'product-edit' && t === 'products') {{
                        navEl.classList.add('active');
                    }} else {{
                        navEl.classList.toggle('active', t === targetTab);
                    }}
                }}
            }});

            const cfg = tabConfigs[targetTab] || tabConfigs.dashboard;
            const titleEl = document.getElementById('tab-title');
            const subEl = document.getElementById('tab-subtitle');
            const toggleBtn = document.getElementById('btn-toggle-view');

            if (titleEl) titleEl.textContent = cfg.title;
            if (subEl) subEl.textContent = cfg.subtitle;
            if (toggleBtn) toggleBtn.textContent = cfg.toggleBtn;

            if (history.replaceState && targetTab !== 'product-edit') {{
                const newUrl = window.location.pathname + (targetTab === 'dashboard' ? '' : '?tab=' + targetTab);
                window.history.replaceState({{ path: newUrl }}, '', newUrl);
            }}

            if (targetTab === 'sales') {{
                fetchAdminOrders();
            }}

            if (lastMetricsData) {{
                if (targetTab === 'products') renderCatalogTable(lastMetricsData.catalogo_completo);
                if (targetTab === 'devices') renderDevicesView(lastMetricsData.dispositivos_activos, lastMetricsData.metadata);
                if (targetTab === 'alerts') renderAlertsView(lastMetricsData.alertas_recientes);
            }}
        }}

        function toggleTabs() {{
            const allTabs = ['dashboard', 'simulator', 'devices', 'sales', 'products', 'alerts'];
            const activeTab = allTabs.find(t => {{
                const el = document.getElementById('view-' + t);
                return el && el.style.display !== 'none';
            }}) || 'dashboard';
            switchTab(activeTab === 'simulator' ? 'dashboard' : 'simulator');
        }}

        function setQuickPrompt(text) {{
            voiceInputEl.value = text;
            voiceInputEl.focus();
        }}

        function appendLog(text, isBinary = false) {{
            const div = document.createElement('div');
            div.className = 'log-entry' + (isBinary ? ' binary' : '');
            const time = new Date().toLocaleTimeString();
            div.textContent = `[${{time}}] ${{text}}`;
            logEl.prepend(div);
        }}

        let activeSources = [];
        let isAudioMuted = true; // Silenciado por defecto para evitar eco con parlantes de PC

        function updateMuteButtonUi() {{
            const btn = document.getElementById('btn-audio-mute');
            const icon = document.getElementById('audio-mute-icon');
            const label = document.getElementById('audio-mute-label');
            if (!btn) return;
            if (isAudioMuted) {{
                btn.style.borderColor = 'rgba(239, 68, 68, 0.4)';
                btn.style.color = '#f87171';
                btn.style.background = 'rgba(239, 68, 68, 0.1)';
                if (icon) icon.textContent = '🔇';
                if (label) label.textContent = 'Audio Silenciado';
            }} else {{
                btn.style.borderColor = 'rgba(0, 229, 117, 0.4)';
                btn.style.color = '#00e575';
                btn.style.background = 'rgba(0, 229, 117, 0.1)';
                if (icon) icon.textContent = '🔊';
                if (label) label.textContent = 'Audio Activo';
            }}
        }}

        function toggleAudioMute() {{
            isAudioMuted = !isAudioMuted;
            if (isAudioMuted) {{
                stopAllAudio();
            }}
            updateMuteButtonUi();
        }}

        function stopAllAudio() {{
            for (const s of activeSources) {{
                try {{ s.stop(); }} catch (e) {{}}
            }}
            activeSources = [];
            if (audioCtx) {{
                nextAudioTime = audioCtx.currentTime;
            }}
        }}

        function playPcm16Chunk(arrayBuffer) {{
            try {{
                if (isAudioMuted) return;
                if (!audioCtx) {{
                    audioCtx = new (window.AudioContext || window.webkitAudioContext)({{ sampleRate: 16000 }});
                }}
                if (audioCtx.state === 'suspended') {{
                    audioCtx.resume();
                }}
                const int16 = new Int16Array(arrayBuffer);
                if (int16.length === 0) return;
                const float32 = new Float32Array(int16.length);
                for (let i = 0; i < int16.length; i++) {{
                    float32[i] = int16[i] / 32768.0;
                }}
                const audioBuffer = audioCtx.createBuffer(1, float32.length, 16000);
                audioBuffer.getChannelData(0).set(float32);
                const source = audioCtx.createBufferSource();
                source.buffer = audioBuffer;

                const gainNode = audioCtx.createGain();
                const now = audioCtx.currentTime;
                if (nextAudioTime < now) {{
                    nextAudioTime = now + 0.01;
                    // Rampa suave de 15ms para eliminar cualquier chasquido o pop inicial
                    gainNode.gain.setValueAtTime(0.001, nextAudioTime);
                    gainNode.gain.linearRampToValueAtTime(1.0, nextAudioTime + 0.015);
                }} else {{
                    gainNode.gain.setValueAtTime(1.0, nextAudioTime);
                }}

                source.connect(gainNode);
                gainNode.connect(audioCtx.destination);

                source.start(nextAudioTime);
                nextAudioTime += audioBuffer.duration;
                activeSources.push(source);
                source.onended = () => {{
                    const idx = activeSources.indexOf(source);
                    if (idx > -1) activeSources.splice(idx, 1);
                }};
            }} catch (e) {{}}
        }}

        function showRobotFace(stateName = 'IDLE', forceUnlock = false) {{
            const normState = (stateName || 'IDLE').toUpperCase();
            if (simStatePillEl) simStatePillEl.textContent = normState;
            faceBoxEl.setAttribute('data-state', normState);
            faceLabelEl.textContent = `EL BICHO: ${{normState}}`;

            if (forceUnlock) {{
                visualOverlayLocked = false;
            }}

            if (!visualOverlayLocked) {{
                previewImgEl.style.display = 'none';
                paidBoxEl.style.display = 'none';
                faceBoxEl.style.display = 'flex';
                backFaceBtnEl.style.display = 'none';
                const descriptions = {{
                    IDLE: 'El Bicho en espera (IDLE)',
                    LISTENING: 'El Bicho escuchando micrófono...',
                    THINKING: 'El Bicho pensando respuesta IA...',
                    SPEAKING: 'El Bicho hablando (Audio PCM 16kHz)...'
                }};
                captionEl.textContent = descriptions[normState] || `Estado: ${{normState}}`;
            }}
        }}

        function updateTftPreview(imageUrl, label) {{
            if (!imageUrl) return;
            visualOverlayLocked = true;
            paidBoxEl.style.display = 'none';
            faceBoxEl.style.display = 'none';
            const previewUrl = new URL(imageUrl, window.location.href);
            previewUrl.searchParams.set('_preview', Date.now().toString());
            previewImgEl.src = previewUrl.toString();
            previewImgEl.style.display = 'block';
            backFaceBtnEl.style.display = 'block';
            captionEl.textContent = label || 'Imagen 240x240 cargada';
        }}

        function showTftPaidScreen(orderId, amount, message) {{
            visualOverlayLocked = true;
            previewImgEl.style.display = 'none';
            faceBoxEl.style.display = 'none';
            paidBoxEl.style.display = 'flex';
            backFaceBtnEl.style.display = 'block';
            paidAmountEl.textContent = amount || 'Bs. 140.00';
            paidOrderEl.textContent = (orderId || 'ORD-7158e33a').slice(0, 18);
            captionEl.textContent = message || '¡Pago recibido con éxito!';
        }}

        function handleVisualEventPayload(ev, forceFaceOnState = false) {{
            if (!ev || !ev.type) return;
            if (ev.type === 'SHOW_PRODUCT' && ev.image_url) {{
                updateTftPreview(ev.image_url, `${{ev.name}} (${{ev.price}})`);
            }} else if (ev.type === 'SHOW_QR' && ev.qr_image_url) {{
                updateTftPreview(ev.qr_image_url, `QR ${{ev.order_id}} (${{ev.amount}})`);
            }} else if (ev.type === 'PAYMENT_CONFIRMED') {{
                showTftPaidScreen(ev.order_id, ev.amount, ev.message);
            }} else if (ev.type === 'PEOPLE_COUNT_UPDATED') {{
                const inEl = document.getElementById('kpi-people-in');
                const outEl = document.getElementById('kpi-people-out');
                const occEl = document.getElementById('kpi-people-occ');
                if (inEl && ev.total_in !== undefined) inEl.textContent = ev.total_in;
                if (outEl && ev.total_out !== undefined) outEl.textContent = ev.total_out;
                if (occEl && ev.current_occupancy !== undefined) occEl.textContent = ev.current_occupancy;
            }} else if (ev.type === 'INTERRUPT') {{
                stopAllAudio();
                showRobotFace('LISTENING', true);
            }} else if (ev.type === 'STATE' && ev.state) {{
                const st = ev.state.toUpperCase();
                if (st === 'SPEAKING' || st === 'LISTENING') {{
                    stopAllAudio();
                }}
                const shouldUnlock = forceFaceOnState || st === 'LISTENING' || st === 'THINKING' || st === 'SPEAKING' || st === 'IDLE';
                showRobotFace(st, shouldUnlock);
            }} else if (ev.type === 'BOT_REPLY' && (ev.message || ev.text)) {{
                appendLog(`Donnie -> "${{ev.message || ev.text}}"`);
                showRobotFace('SPEAKING', true);
            }}
        }}

        async function trigger(eventName) {{
            try {{
                if (['idle', 'listening', 'thinking', 'speaking'].includes(eventName)) {{
                    showRobotFace(eventName.toUpperCase(), true);
                }}
                const res = await fetch(`/iot/simulate/${{eventName}}`, {{
                    method: 'POST',
                    headers: {{ 'X-Device-Token': TOKEN }}
                }});
                const data = await res.json();
                if (data && data.payload) {{
                    const isStateBtn = ['idle', 'listening', 'thinking', 'speaking'].includes(eventName);
                    handleVisualEventPayload(data.payload, isStateBtn);
                }}
                appendLog(`POST /iot/simulate/${{eventName}} -> notificados: ${{data.clients_notified}}`);
            }} catch (err) {{
                appendLog(`Error al disparar ${{eventName}}: ${{err}}`);
            }}
        }}

        async function confirmRealPayment() {{
            try {{
                const res = await fetch('/iot/confirm-payment', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                        'X-Device-Token': TOKEN
                    }},
                    body: JSON.stringify({{ speak: true }})
                }});
                const data = await res.json();
                showTftPaidScreen(data.order_id, data.amount, '¡Pago recibido con éxito!');
                appendLog(`POST /iot/confirm-payment -> orden=${{data.order_id}} (${{data.amount}}) db_updated=${{data.db_updated}}`);
                fetchMetrics();
            }} catch (err) {{
                appendLog(`Error al confirmar pago: ${{err}}`);
            }}
        }}

        let recognition = null;
        let isRecordingSpeech = false;

        function initSpeechRecognition() {{
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
                appendLog('[VOZ] Tu navegador no soporta Web Speech API directa. Podés escribir en el campo y hacer clic en Enviar.');
                return null;
            }}
            const rec = new SpeechRecognition();
            rec.lang = 'es-419';
            rec.continuous = false;
            rec.interimResults = true;

            rec.onstart = function() {{
                isRecordingSpeech = true;
                const btn = document.getElementById('btn-mic');
                if (btn) {{
                    btn.innerHTML = '🔴 Escuchando...';
                    btn.style.background = '#ef4444';
                    btn.style.borderColor = '#dc2626';
                }}
                showRobotFace('LISTENING', true);
                appendLog('[MIC] Micrófono abierto. Hablá ahora...');
            }};

            rec.onresult = function(event) {{
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {{
                    transcript += event.results[i][0].transcript;
                }}
                if (voiceInputEl) {{
                    voiceInputEl.value = transcript;
                }}
            }};

            rec.onerror = function(event) {{
                console.error('Speech error', event);
                appendLog(`[MIC] Aviso de micrófono: ${{event.error}}`);
                stopSpeechRecording();
            }};

            rec.onend = function() {{
                stopSpeechRecording();
                const text = (voiceInputEl.value || '').trim();
                if (text) {{
                    sendVoiceTurn();
                }}
            }};

            return rec;
        }}

        function toggleSpeechRecording() {{
            if (isRecordingSpeech) {{
                if (recognition) recognition.stop();
                stopSpeechRecording();
            }} else {{
                if (!recognition) recognition = initSpeechRecognition();
                if (recognition) {{
                    try {{
                        recognition.start();
                    }} catch (e) {{
                        console.warn(e);
                    }}
                }} else {{
                    sendVoiceTurn();
                }}
            }}
        }}

        function stopSpeechRecording() {{
            isRecordingSpeech = false;
            const btn = document.getElementById('btn-mic');
            if (btn) {{
                btn.innerHTML = '🎤 Dictar por Micrófono';
                btn.style.background = '#0f172a';
                btn.style.borderColor = '#334155';
            }}
        }}

        async function sendVoiceTurn() {{
            const text = (voiceInputEl.value || '').trim();
            if (!text) {{
                appendLog('[AVISO] Escribe un mensaje o haz clic en "Empezar a Hablar".');
                return;
            }}
            showRobotFace('THINKING', true);
            appendLog(`Usuario -> "${{text}}"`);
            try {{
                const res = await fetch('/iot/voice-turn', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                        'X-Device-Token': TOKEN
                    }},
                    body: JSON.stringify({{ text, device_id: 'ESP32-TOTEM-01' }})
                }});
                if (!res.ok) {{
                    const errBody = await res.json().catch(() => ({{}}));
                    appendLog(`Error HTTP ${{res.status}}: ${{errBody.detail || res.statusText}}`);
                    showRobotFace('IDLE', true);
                    return;
                }}
                const data = await res.json();
                if (typeof data.tokens_used === 'number') {{
                    tokenBadgeEl.textContent = `Tokens: ${{data.tokens_used}} tokens`;
                }}
                if (data.visual_event) {{
                    handleVisualEventPayload(data.visual_event, false);
                }} else {{
                    showRobotFace('SPEAKING', true);
                }}
                appendLog(
                    `Donnie (${{data.intent}}) [${{data.tokens_used ?? 0}} tokens] -> "${{data.message}}" (${{data.pcm_bytes_sent}} bytes PCM)`
                );
            }} catch (err) {{
                appendLog(`Error en /iot/voice-turn: ${{err}}`);
                showRobotFace('IDLE', true);
            }}
        }}

        async function refreshByokStatus() {{
            try {{
                const res = await fetch('/iot/llm-config', {{
                    headers: {{ 'X-Device-Token': TOKEN }}
                }});
                const data = await res.json();
                byokProviderEl.value = data.provider || 'gemini';
                if (data.has_custom_key) {{
                    byokStatusEl.textContent = `Llave: ${{data.masked_key}} (${{data.provider.toUpperCase()}})`;
                }} else {{
                    byokStatusEl.textContent = 'Llave del Servidor (.env)';
                }}
            }} catch (e) {{}}
        }}

        async function saveByokConfig() {{
            const provider = byokProviderEl.value;
            const apiKey = (byokKeyInputEl.value || '').trim();
            try {{
                const res = await fetch('/iot/llm-config', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                        'X-Device-Token': TOKEN
                    }},
                    body: JSON.stringify({{ provider, api_key: apiKey }})
                }});
                const data = await res.json();
                byokKeyInputEl.value = '';
                await refreshByokStatus();
                appendLog(`BYOK actualizado -> proveedor=${{data.provider}}, custom=${{data.has_custom_key}}`);
            }} catch (err) {{
                appendLog(`Error guardando BYOK: ${{err}}`);
            }}
        }}

        async function clearByokConfig() {{
            try {{
                const provider = byokProviderEl.value;
                await fetch('/iot/llm-config', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                        'X-Device-Token': TOKEN
                    }},
                    body: JSON.stringify({{ provider, api_key: '' }})
                }});
                byokKeyInputEl.value = '';
                await refreshByokStatus();
                appendLog('BYOK restaurado a las llaves por defecto.');
            }} catch (err) {{
                appendLog(`Error limpiando BYOK: ${{err}}`);
            }}
        }}

        async function fetchMetrics() {{
            try {{
                const res = await fetch('/iot/dashboard/metrics', {{
                    headers: {{ 'X-Device-Token': TOKEN }}
                }});
                if (!res.ok) return;
                const data = await res.json();
                renderMetrics(data);

                const countRes = await fetch('/iot/events/people-count');
                if (countRes.ok) {{
                    const cData = await countRes.json();
                    if (cData && cData.data) {{
                        const inEl = document.getElementById('kpi-people-in');
                        const outEl = document.getElementById('kpi-people-out');
                        const occEl = document.getElementById('kpi-people-occ');
                        if (inEl) inEl.textContent = cData.data.total_in;
                        if (outEl) outEl.textContent = cData.data.total_out;
                        if (occEl) occEl.textContent = cData.data.current_occupancy;
                    }}
                }}
            }} catch (err) {{
                console.error('Error cargando métricas:', err);
            }}
        }}

        function renderMetrics(data) {{
            if (!data || !data.kpis) return;
            lastMetricsData = data;
            const k = data.kpis;
            document.getElementById('kpi-ventas').textContent = k.ventas_completadas.valor;
            document.getElementById('kpi-mensajes').textContent = k.mensajes_por_venta.valor;
            document.getElementById('kpi-conversion').textContent = k.conversion_compra.valor;
            document.getElementById('kpi-totems').textContent = k.totems_operativos.valor;
            document.getElementById('revenue-total-val').textContent = k.ingresos_totales_bs;

            const badgeEl = document.getElementById('totem-status-badge');
            if (badgeEl && data.metadata) {{
                const devs = data.metadata.active_devices || 0;
                badgeEl.textContent = devs > 0 ? `• ${{devs}} en línea` : '• Standby';
                badgeEl.className = devs > 0 ? 'status-pill normal' : 'status-pill warn';
            }}

            if (data.embudo && data.embudo.length >= 4) {{
                document.getElementById('funnel-c1').textContent = data.embudo[0].conteo.toLocaleString();
                document.getElementById('funnel-c2').textContent = data.embudo[1].conteo.toLocaleString();
                document.getElementById('funnel-c3').textContent = data.embudo[2].conteo.toLocaleString();
                document.getElementById('funnel-c4').textContent = data.embudo[3].conteo.toLocaleString();
            }}

            // Actualizar productos top dinámicamente
            if (data.productos_top && data.productos_top.length > 0) {{
                const prodCont = document.getElementById('top-products-container');
                if (prodCont) {{
                    prodCont.innerHTML = data.productos_top.map(p => `
                        <div class="product-row">
                            <div class="product-rank">${{p.rank}}</div>
                            <img class="product-thumb" src="${{p.image_url}}" alt="${{p.name}}" onerror="this.style.opacity='0.5'">
                            <div class="product-info">
                                <div class="product-name">${{p.name}}</div>
                                <div class="product-queries">${{p.consultas}} consultas/ventas &bull; ${{p.precio}}</div>
                            </div>
                            <div class="product-share">${{p.share_pct}}%</div>
                        </div>
                    `).join('');
                }}
            }}

            // Actualizar telemetría IoT dinámica
            if (data.telemetria_iot && data.telemetria_iot.length > 0) {{
                const tableBody = document.getElementById('iot-table-body');
                if (tableBody) {{
                    const iconMap = {{
                        thermometer: '🌡️',
                        wifi: '📶',
                        screen: '🖥️',
                        mic: '🎙️',
                        chip: '⚡'
                    }};
                    tableBody.innerHTML = data.telemetria_iot.map(n => `
                        <tr>
                            <td>
                                <div class="iot-node-label">
                                    <span>${{iconMap[n.icono] || '⚡'}}</span>
                                    <span>${{n.nombre}}</span>
                                </div>
                            </td>
                            <td class="iot-node-val">${{n.valor}}</td>
                            <td style="text-align: right;">
                                <span class="status-pill ${{n.estado === 'Normal' || n.estado === 'Activo' ? 'normal' : 'warn'}}">${{n.estado}}</span>
                            </td>
                        </tr>
                    `).join('');
                }}
            }}

            // Actualizar alertas
            if (data.alertas_recientes && data.alertas_recientes.length > 0) {{
                const alertsCont = document.getElementById('alerts-container');
                if (alertsCont) {{
                    alertsCont.innerHTML = data.alertas_recientes.map(a => `
                        <div class="alert-card">
                            <div class="alert-icon ${{a.nivel}}">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                            </div>
                            <div class="alert-body">
                                <div class="alert-title">${{a.titulo}}</div>
                                <div class="alert-time">${{a.tiempo}} &bull; ${{a.ubicacion}}</div>
                            </div>
                            <span class="alert-arrow">&rsaquo;</span>
                        </div>
                    `).join('');
                }}
            }}

            // Actualizar curva de ventas (7 días)
            if (data.rendimiento_ventas && data.rendimiento_ventas.puntos) {{
                const pts = data.rendimiento_ventas.puntos;
                const montos = pts.map(p => p.monto);
                const maxMonto = Math.max(...montos, 1.0);
                const w = 320, h = 120, padY = 20, effH = h - padY * 2;
                const coords = pts.map((p, i) => {{
                    const x = 10 + i * (300 / Math.max(1, pts.length - 1));
                    const y = h - padY - (p.monto / maxMonto) * effH;
                    return {{ x: Math.round(x), y: Math.round(y) }};
                }});
                const pathD = coords.reduce((acc, pt, i) => `${{acc}} ${{i === 0 ? 'M' : 'L'}} ${{pt.x}},${{pt.y}}`, '');
                const areaD = `${{pathD}} L ${{coords[coords.length - 1].x}},${{h}} L ${{coords[0].x}},${{h}} Z`;
                const circles = coords.map((c, i) => `<circle cx="${{c.x}}" cy="${{c.y}}" r="${{i === coords.length - 1 ? 4.5 : 3}}" fill="${{i === coords.length - 1 ? '#ffffff' : '#00e575'}}" stroke="#00e575" stroke-width="2" />`).join('');

                const svgEl = document.getElementById('sales-chart-svg');
                if (svgEl) {{
                    svgEl.innerHTML = `
                        <defs>
                            <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="0%" stop-color="#00e575" stop-opacity="0.32" />
                                <stop offset="100%" stop-color="#00e575" stop-opacity="0.00" />
                            </linearGradient>
                        </defs>
                        <line x1="0" y1="20" x2="320" y2="20" stroke="#18232e" stroke-dasharray="3,3" />
                        <line x1="0" y1="60" x2="320" y2="60" stroke="#18232e" stroke-dasharray="3,3" />
                        <line x1="0" y1="100" x2="320" y2="100" stroke="#18232e" stroke-dasharray="3,3" />
                        <path d="${{areaD}}" fill="url(#areaGradient)" />
                        <path d="${{pathD}}" fill="none" stroke="#00e575" stroke-width="2.5" />
                        ${{circles}}
                    `;
                }}

                const datesEl = document.getElementById('chart-dates-row');
                if (datesEl) {{
                    datesEl.innerHTML = pts.map(p => `<span>${{p.fecha}}</span>`).join('');
                }}
            }}

            // Actualizar pestañas expandidas (Ventas, Catálogo, Dispositivos, Alertas)
            renderSalesTable(data.ordenes_recientes);
            renderCatalogTable(data.catalogo_completo);
            renderDevicesView(data.dispositivos_activos, data.metadata);
            renderAlertsView(data.alertas_recientes);
        }}

        let cachedOrdersList = [];
        let currentOrderFilter = 'all';
        let activeQrModalData = {{ uuid: '', total: 0.0, orderId: null }};

        function setOrderFilter(status) {{
            currentOrderFilter = status;
            ['all', 'paid', 'pending', 'cancelled'].forEach(s => {{
                const btn = document.getElementById('order-filter-' + s);
                if (btn) btn.classList.toggle('active', s === status);
            }});
            applyOrderFilters();
        }}

        function filterSalesTable() {{
            applyOrderFilters();
        }}

        function applyOrderFilters() {{
            const q = (document.getElementById('sales-search-input')?.value || '').toLowerCase().trim();
            const filtered = cachedOrdersList.filter(o => {{
                const matchesStatus = (currentOrderFilter === 'all') || (o.status === currentOrderFilter);
                if (!matchesStatus) return false;
                if (!q) return true;
                const searchStr = `${{o.id}} ${{o.uuid}} ${{o.customer_name}} ${{o.customer_phone}} ${{o.items_summary}} ${{o.voucher_id}} ${{o.payment_method}}`.toLowerCase();
                return searchStr.includes(q);
            }});
            renderSalesTableRows(filtered);
        }}

        async function fetchAdminOrders() {{
            try {{
                const res = await fetch(`/api/admin/orders?token=${{encodeURIComponent(TOKEN)}}`);
                if (!res.ok) return;
                const data = await res.json();
                cachedOrdersList = data.orders || [];

                if (data.kpis) {{
                    const k = data.kpis;
                    const totalEl = document.getElementById('sales-kpi-total');
                    const paidEl = document.getElementById('sales-kpi-paid');
                    const pendingEl = document.getElementById('sales-kpi-pending');
                    const avgEl = document.getElementById('sales-kpi-avg');

                    if (totalEl) totalEl.textContent = `Bs. ${{k.paid_revenue.toLocaleString('es-BO', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }})}}`;
                    if (paidEl) paidEl.textContent = k.paid_count;
                    if (pendingEl) pendingEl.textContent = k.pending_count;
                    if (avgEl) avgEl.textContent = `Bs. ${{k.average_ticket.toFixed(2)}}`;
                }}

                applyOrderFilters();
            }} catch (err) {{
                console.error('Error cargando órdenes de administración:', err);
            }}
        }}

        function renderSalesTable(fallbackOrders) {{
            if (cachedOrdersList.length === 0) {{
                if (fallbackOrders && fallbackOrders.length > 0) {{
                    cachedOrdersList = fallbackOrders;
                }}
                fetchAdminOrders();
            }} else {{
                applyOrderFilters();
            }}
        }}

        function renderSalesTableRows(orders) {{
            const tbody = document.getElementById('sales-table-body');
            if (!tbody) return;

            if (!orders || orders.length === 0) {{
                tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-sub); padding:30px;">No se encontraron órdenes con el criterio seleccionado.</td></tr>`;
                return;
            }}

            tbody.innerHTML = orders.map(o => {{
                let badgeClass = 'warn';
                let badgeText = '⏳ PENDIENTE';
                if (o.status === 'paid') {{
                    badgeClass = 'normal';
                    badgeText = '✔ PAGADO';
                }} else if (o.status === 'cancelled') {{
                    badgeClass = 'danger';
                    badgeText = '❌ CANCELADO';
                }}

                const uuidShort = (o.uuid || '').slice(0, 8);
                const safeUuid = o.uuid || '';
                const safeAmount = (o.total || 0.0).toFixed(2);
                const voucherBadge = o.voucher_id 
                    ? `<div style="font-family:'JetBrains Mono',monospace; font-size:0.70rem; color:var(--primary); margin-top:2px;">Voucher: ${{o.voucher_id}}</div>`
                    : '';

                const customerDisplay = `
                    <div style="font-weight:600; color:#ffffff;">${{o.customer_name || 'Cliente Tótem'}}</div>
                    <div style="font-size:0.74rem; color:var(--text-sub); font-family:'JetBrains Mono',monospace;">📱 ${{o.customer_phone || 'Presencial'}}</div>
                `;

                return `
                    <tr>
                        <td>
                            <strong style="color:#ffffff;">#${{o.id}}</strong>
                            <div style="font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:var(--text-sub);">${{uuidShort}}...</div>
                        </td>
                        <td style="font-size:0.78rem; color:var(--text-muted);">${{o.created_at}}</td>
                        <td>
                            ${{customerDisplay}}
                        </td>
                        <td>
                            <div style="font-weight:600; color:#ffffff; font-size:0.84rem;">${{o.items_summary}}</div>
                            <div style="font-size:0.70rem; color:var(--text-sub);">${{o.items_count || 1}} producto(s) en orden</div>
                        </td>
                        <td>
                            <div style="font-size:0.80rem; color:var(--text-muted);">${{o.payment_method}}</div>
                            ${{voucherBadge}}
                        </td>
                        <td>
                            <span class="status-pill ${{badgeClass}}" style="cursor:pointer;" title="Click para ver detalle y cambiar estado" onclick="openOrderDetailModal(${{o.id}})">
                                ${{badgeText}}
                            </span>
                        </td>
                        <td style="text-align: right; font-weight:700; color:var(--primary); font-size:0.92rem;">
                            Bs. ${{safeAmount}}
                        </td>
                        <td style="text-align: center; white-space: nowrap;">
                            <div style="display: inline-flex; gap: 6px; align-items: center; justify-content: center;">
                                <button class="btn-table-sm btn-edit" title="Ver Detalle de Orden y Cliente" onclick="openOrderDetailModal(${{o.id}})">
                                    👁️ Detalle
                                </button>
                                <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Ver QR BNB" onclick="openOrderQrModal('${{safeUuid}}', ${{safeAmount}}, ${{o.id}})">
                                    💳 QR
                                </button>
                                <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Proyectar QR en pantalla ST7789" onclick="showOrderQrOnTotem('${{safeUuid}}', 'Bs. ${{safeAmount}}')">
                                    🖥️
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            }}).join('');
        }}

        async function openOrderDetailModal(orderId) {{
            const modal = document.getElementById('order-detail-modal');
            const bodyEl = document.getElementById('detail-modal-body');
            const footerEl = document.getElementById('detail-modal-footer');
            const titleEl = document.getElementById('detail-modal-title');

            if (!modal || !bodyEl) return;
            if (titleEl) titleEl.textContent = `Detalle de Orden #${{orderId}}`;
            bodyEl.innerHTML = `<div style="text-align:center; padding:30px; color:var(--text-sub);">⏳ Cargando detalles de la orden #${{orderId}}...</div>`;
            if (footerEl) footerEl.innerHTML = `<button type="button" class="btn btn-secondary" onclick="closeOrderDetailModal()">Cerrar</button>`;
            modal.classList.add('active');

            try {{
                const res = await fetch(`/api/admin/orders/${{orderId}}?token=${{encodeURIComponent(TOKEN)}}`);
                if (!res.ok) throw new Error(`HTTP ${{res.status}}`);
                const data = await res.json();
                const o = data.order;

                let badgeHtml = '<span class="status-pill warn">⏳ PENDIENTE</span>';
                if (o.status === 'paid') badgeHtml = '<span class="status-pill normal">✔ PAGADA</span>';
                else if (o.status === 'cancelled') badgeHtml = '<span class="status-pill danger">❌ CANCELADA</span>';

                let bnbHtml = '';
                if (o.bnb_payment) {{
                    const b = o.bnb_payment;
                    const paidDateStr = b.paid_at ? `&bull; Pagado el: <strong>${{b.paid_at}}</strong>` : '';
                    const voucherStr = b.voucher_id ? `<span style="font-family:'JetBrains Mono',monospace; color:var(--primary); font-weight:700;">${{b.voucher_id}}</span>` : 'Sin voucher emitido';
                    bnbHtml = `
                        <div style="background:rgba(0,229,117,0.06); border:1px solid rgba(0,229,117,0.2); border-radius:10px; padding:14px; margin-top:14px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                                <strong style="color:var(--primary); font-size:0.86rem;">💳 Comprobante Transaccional BNB QR</strong>
                                <span class="status-pill ${{b.status === 'completed' || b.status === 'PAID' ? 'normal' : 'warn'}}">${{b.status.toUpperCase()}}</span>
                            </div>
                            <div style="font-size:0.80rem; color:var(--text-muted); display:flex; flex-direction:column; gap:4px;">
                                <div>Voucher Bancario: ${{voucherStr}}</div>
                                <div>Glosa Legal: <em>${{b.gloss || 'Sin glosa'}}</em></div>
                                <div>Monto BNB: <strong>Bs. ${{b.amount.toFixed(2)}}</strong> ${{paidDateStr}}</div>
                            </div>
                        </div>
                    `;
                }}

                const itemsRows = (o.items || []).map(it => `
                    <tr>
                        <td style="width:40px;">
                            <img src="${{it.image_url || '/iot/product-image/catalogo-general?token=' + encodeURIComponent(TOKEN)}}" 
                                 alt="${{it.name}}" 
                                 style="width:36px; height:36px; border-radius:6px; object-fit:cover; border:1px solid var(--border);" />
                        </td>
                        <td>
                            <strong style="color:#ffffff; font-size:0.84rem;">${{it.name}}</strong>
                            <div style="font-size:0.72rem; color:var(--text-sub);">${{it.category}} &bull; slug: ${{it.slug}}</div>
                        </td>
                        <td style="text-align:center; font-weight:600;">${{it.quantity}}</td>
                        <td style="text-align:right; font-size:0.82rem; color:var(--text-muted);">Bs. ${{it.unit_price.toFixed(2)}}</td>
                        <td style="text-align:right; font-weight:700; color:var(--primary); font-size:0.88rem;">Bs. ${{it.subtotal.toFixed(2)}}</td>
                    </tr>
                `).join('');

                const cleanPhone = (o.customer.phone || '').replace(/[^0-9]/g, '');
                const waLink = cleanPhone.length >= 8
                    ? `<a href="https://wa.me/${{cleanPhone}}" target="_blank" style="color:var(--primary); text-decoration:none; margin-left:8px; font-size:0.75rem;">📲 Abrir WhatsApp</a>`
                    : '';

                bodyEl.innerHTML = `
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; background:#06090d; border:1px solid var(--border); border-radius:10px; padding:14px;">
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Identificador</div>
                            <div style="font-size:0.95rem; font-weight:700; color:#ffffff;">Orden #${{o.id}} ${{badgeHtml}}</div>
                            <div style="font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:var(--text-sub);">${{o.uuid}}</div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Fecha y Creación</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">${{o.created_at}}</div>
                            <div style="font-size:0.74rem; color:var(--text-muted);">Método: ${{o.payment_method}}</div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Cliente / Canal</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">${{o.customer.name}}</div>
                            <div style="font-size:0.78rem; color:var(--text-muted); font-family:'JetBrains Mono',monospace;">
                                📱 ${{o.customer.phone}} ${{waLink}}
                            </div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Atención IA</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">
                                ${{o.customer.is_ai_enabled ? '🤖 Modo Autónomo Activo' : '👨‍💼 Agente Manual'}}
                            </div>
                            <div style="font-size:0.74rem; color:var(--text-sub);">
                                ${{o.customer.interaction_count}} mensajes en historial
                            </div>
                        </div>
                    </div>

                    <div style="margin-top:14px;">
                        <div style="font-size:0.84rem; font-weight:700; color:#ffffff; margin-bottom:8px;">Desglose de Productos</div>
                        <table class="darko-table" style="font-size:0.82rem;">
                            <thead>
                                <tr>
                                    <th></th>
                                    <th>Producto</th>
                                    <th style="text-align:center;">Cant.</th>
                                    <th style="text-align:right;">Precio</th>
                                    <th style="text-align:right;">Subtotal</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${{itemsRows}}
                            </tbody>
                        </table>
                    </div>

                    <div style="display:flex; justify-content:space-between; align-items:center; background:#06090d; border:1px solid var(--border); border-radius:10px; padding:12px 18px; margin-top:10px;">
                        <span style="font-size:0.90rem; font-weight:600; color:var(--text-muted);">Total a Liquidar:</span>
                        <span style="font-size:1.4rem; font-weight:800; color:var(--primary);">Bs. ${{o.total.toFixed(2)}}</span>
                    </div>

                    ${{bnbHtml}}
                `;

                let statusButtons = '';
                if (o.status !== 'paid') {{
                    statusButtons += `
                        <button type="button" class="btn btn-primary" onclick="updateOrderStatusAction(${{o.id}}, 'paid')">
                            ✔ Marcar como Pagada
                        </button>
                    `;
                }} else {{
                    statusButtons += `
                        <button type="button" class="btn btn-secondary" onclick="updateOrderStatusAction(${{o.id}}, 'pending')">
                            ⏳ Marcar como Pendiente
                        </button>
                    `;
                }}
                if (o.status !== 'cancelled') {{
                    statusButtons += `
                        <button type="button" class="btn btn-secondary" style="color:var(--badge-danger-text);" onclick="updateOrderStatusAction(${{o.id}}, 'cancelled')">
                            ❌ Cancelar Orden
                        </button>
                    `;
                }}

                footerEl.innerHTML = `
                    <button type="button" class="btn btn-secondary" onclick="closeOrderDetailModal()">Cerrar</button>
                    <button type="button" class="btn btn-secondary" onclick="openOrderQrModal('${{o.uuid}}', ${{o.total}}, ${{o.id}})">
                        💳 Ver QR BNB
                    </button>
                    <button type="button" class="btn btn-secondary" onclick="showOrderQrOnTotem('${{o.uuid}}', 'Bs. ${{o.total.toFixed(2)}}')">
                        🖥️ Proyectar en Tótem
                    </button>
                    ${{statusButtons}}
                `;

            }} catch (err) {{
                bodyEl.innerHTML = `<div style="text-align:center; padding:30px; color:var(--badge-danger-text);">❌ Error al cargar orden: ${{err.message}}</div>`;
            }}
        }}

        function closeOrderDetailModal() {{
            const modal = document.getElementById('order-detail-modal');
            if (modal) modal.classList.remove('active');
        }}

        async function updateOrderStatusAction(orderId, newStatus) {{
            try {{
                const res = await fetch(`/api/admin/orders/${{orderId}}/status?token=${{encodeURIComponent(TOKEN)}}`, {{
                    method: 'PATCH',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ status: newStatus }})
                }});
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${{res.status}}`);

                showToast(data.message || `Orden #${{orderId}} actualizada`, 'success');
                openOrderDetailModal(orderId);
                fetchAdminOrders();
                fetchMetrics();
            }} catch (err) {{
                showToast(`Error al cambiar estado: ${{err.message}}`, 'error');
            }}
        }}

        function openOrderQrModal(uuid, amount, orderId) {{
            activeQrModalData = {{ uuid: uuid, total: amount, orderId: orderId }};
            const modal = document.getElementById('order-qr-modal');
            const imgEl = document.getElementById('qr-modal-img');
            const amountEl = document.getElementById('qr-modal-amount');
            const refEl = document.getElementById('qr-modal-ref');
            const titleEl = document.getElementById('qr-modal-title');

            if (!modal) return;
            const amtNum = parseFloat(amount) || 0.0;
            if (titleEl) titleEl.textContent = `Código QR BNB — Orden #${{orderId || ''}}`;
            if (amountEl) amountEl.textContent = `Bs. ${{amtNum.toFixed(2)}}`;
            if (refEl) refEl.textContent = `UUID: ${{uuid}}`;
            if (imgEl) imgEl.src = `/iot/qr-image/${{uuid}}?amount=${{amtNum.toFixed(2)}}&token=${{encodeURIComponent(TOKEN)}}`;

            modal.classList.add('active');
        }}

        function closeOrderQrModal() {{
            const modal = document.getElementById('order-qr-modal');
            if (modal) modal.classList.remove('active');
        }}

        function projectActiveQrOnTotem() {{
            if (!activeQrModalData || !activeQrModalData.uuid) return;
            const safeAmount = `Bs. ${{Number(activeQrModalData.total).toFixed(2)}}`;
            showOrderQrOnTotem(activeQrModalData.uuid, safeAmount);
            showToast('QR proyectado en pantalla ST7789 del tótem', 'success');
            closeOrderQrModal();
        }}

        function renderCatalogTable(catalog) {{
            if (!catalog) return;
            const tbody = document.getElementById('catalog-table-body');
            const totalEl = document.getElementById('prod-kpi-total');
            const ragEl = document.getElementById('prod-kpi-rag');
            const imagesEl = document.getElementById('prod-kpi-images');

            let syncedCount = 0;
            let imagesCount = 0;

            catalog.forEach(p => {{
                if (p.is_rag_synced) syncedCount++;
                if (p.image_url) imagesCount++;
            }});

            if (totalEl) totalEl.textContent = catalog.length;
            if (ragEl) ragEl.textContent = `${{syncedCount}}/${{catalog.length}}`;
            if (imagesEl) imagesEl.textContent = imagesCount;

            if (tbody) {{
                if (catalog.length === 0) {{
                    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--text-sub); padding:30px;">No se encontraron productos en ecommerce_db.</td></tr>`;
                    return;
                }}
                tbody.innerHTML = catalog.map(p => {{
                    const ragBadge = p.is_rag_synced
                        ? `<span class="badge-rag-synced">✔ Vectorizado en RAG</span>`
                        : `<span class="badge-rag-pending">⏳ Pendiente de Sync</span>`;

                    const fallbackImg = `/iot/product-image/${{p.slug}}?token=${{encodeURIComponent(TOKEN)}}`;
                    const displayImg = p.image_url ? p.image_url : fallbackImg;
                    const safeName = (p.name || '').replace(/'/g, "\\'");

                    return `
                        <tr>
                            <td>
                                <img class="tbl-thumb" src="${{displayImg}}" alt="${{p.name}}" onerror="this.src='${{fallbackImg}}'" />
                            </td>
                            <td>
                                <strong style="color:#ffffff;">${{p.name}}</strong>
                                <div style="font-size:0.72rem; color:var(--text-sub); font-family:'JetBrains Mono',monospace;">slug: ${{p.slug}} &bull; ${{p.marca}}</div>
                            </td>
                            <td style="font-size:0.80rem; color:var(--text-muted);">${{p.categoria}}</td>
                            <td style="font-weight:700; color:var(--primary); font-size:0.90rem;">Bs. ${{p.precio.toFixed(2)}}</td>
                            <td>
                                <div style="font-size:0.80rem; color:#ffffff;">${{p.variants_count}} variante(s)</div>
                                <div style="font-size:0.72rem; color:var(--text-sub);">${{p.total_stock}} unidades en stock</div>
                            </td>
                            <td>
                                ${{ragBadge}}
                            </td>
                            <td style="text-align: center; white-space: nowrap;">
                                <div style="display: inline-flex; gap: 6px; align-items: center; justify-content: center;">
                                    <button class="btn-table-sm btn-edit" title="Editar Producto y Variantes" onclick="openProductEditor(${{p.id}})">
                                        ✏️ Editar
                                    </button>
                                    <button class="btn-table-sm btn-sync" title="Forzar Sincronización RAG" onclick="syncProductRAGAction(${{p.id}}, '${{safeName}}')">
                                        🔄 RAG
                                    </button>
                                    <button class="btn-table-sm btn-delete" title="Eliminar Producto" onclick="deleteProductAction(${{p.id}}, '${{safeName}}')">
                                        🗑️
                                    </button>
                                    <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Proyectar en pantalla ST7789" onclick="showProductOnTotem('${{p.slug}}', '${{safeName}}', '${{p.precio.toFixed(2)}}')">
                                        🖥️
                                    </button>
                                </div>
                            </td>
                        </tr>
                    `;
                }}).join('');
            }}
        }}

        function renderDevicesView(devices, metadata) {{
            if (!devices) return;
            const container = document.getElementById('devices-cards-container');
            const activeKpiEl = document.getElementById('dev-kpi-active');
            const activeStatusEl = document.getElementById('dev-kpi-active-status');
            const monitorsKpiEl = document.getElementById('dev-kpi-monitors');

            const activeCount = metadata ? (metadata.active_devices || 0) : 0;
            const monitorsCount = metadata ? (metadata.active_monitors || 0) : 1;

            if (activeKpiEl) activeKpiEl.textContent = activeCount;
            if (activeStatusEl) {{
                activeStatusEl.textContent = activeCount > 0 ? `• ${{activeCount}} en línea` : '• Standby';
                activeStatusEl.style.color = activeCount > 0 ? 'var(--primary)' : 'var(--badge-warn-text)';
            }}
            if (monitorsKpiEl) monitorsKpiEl.textContent = monitorsCount;

            if (container) {{
                container.innerHTML = devices.map(d => {{
                    const isOnline = d.status === 'Online' || d.status === 'Activo';
                    const pillClass = isOnline ? 'normal' : 'warn';
                    const tempStr = d.temperature ? `${{d.temperature.toFixed(1)}} °C` : 'N/A';
                    const heapStr = d.free_heap ? `${{Math.round(d.free_heap / 1024)}} KB libres` : 'N/A';
                    const rssiStr = d.wifi_rssi !== null && d.wifi_rssi !== undefined ? (d.wifi_rssi === 0 ? 'Local (Cable/Loop)' : `${{d.wifi_rssi}} dBm`) : 'Sin señal';

                    return `
                        <div class="device-card">
                            <div class="device-card-header">
                                <div>
                                    <div class="device-title">
                                        <span>${{d.tipo.includes('ESP32') ? '📡' : '💻'}}</span>
                                        <span>${{d.device_id}}</span>
                                    </div>
                                    <div class="device-sub">${{d.tipo}} &bull; id: ${{d.client_id}}</div>
                                </div>
                                <span class="status-pill ${{pillClass}}">${{d.status}}</span>
                            </div>

                            <div class="device-specs-grid">
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Wi-Fi / Señal</span>
                                    <span class="device-spec-val">📶 ${{rssiStr}}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Temperatura SoC</span>
                                    <span class="device-spec-val">🌡️ ${{tempStr}}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Memoria RAM Heap</span>
                                    <span class="device-spec-val">⚡ ${{heapStr}}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Display ST7789</span>
                                    <span class="device-spec-val">🖥️ ${{d.pantalla}}</span>
                                </div>
                            </div>

                            <div class="device-actions">
                                <button class="btn-table-action" onclick="trigger('product')" style="flex:1; justify-content:center;">
                                    🖼️ Test Pantalla
                                </button>
                                <button class="btn-table-action" onclick="trigger('speaking')" style="flex:1; justify-content:center;">
                                    🎙️ Test Audio
                                </button>
                                <button class="btn-secondary" onclick="switchTab('simulator')" style="padding:6px 12px; font-size:0.76rem;">
                                    Simulador &rarr;
                                </button>
                            </div>
                        </div>
                    `;
                }}).join('');
            }}
        }}

        function renderAlertsView(alerts) {{
            if (!alerts) return;
            const fullList = document.getElementById('full-alerts-list');
            const countPill = document.getElementById('alerts-count-pill');
            const sidebarBadge = document.getElementById('sidebar-alerts-badge');

            if (countPill) countPill.textContent = `${{alerts.length}} Eventos`;
            if (sidebarBadge) sidebarBadge.textContent = alerts.length;

            if (fullList) {{
                fullList.innerHTML = alerts.map(a => `
                    <div class="alert-card" style="margin-bottom:12px;">
                        <div class="alert-icon ${{a.nivel}}">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                        </div>
                        <div class="alert-body">
                            <div class="alert-title">${{a.titulo}}</div>
                            <div class="alert-time">${{a.tiempo}} &bull; Módulo: ${{a.ubicacion}} &bull; Estado: ${{a.nivel.toUpperCase()}}</div>
                        </div>
                        <span class="status-pill ${{a.nivel === 'normal' ? 'normal' : 'warn'}}">${{a.nivel.toUpperCase()}}</span>
                    </div>
                `).join('');
            }}
        }}

        function filterSalesTable() {{
            const q = (document.getElementById('sales-search-input')?.value || '').toLowerCase().trim();
            const rows = document.querySelectorAll('#sales-table-body tr');
            rows.forEach(r => {{
                const text = r.textContent.toLowerCase();
                r.style.display = text.includes(q) ? '' : 'none';
            }});
        }}

        function filterCatalogTable() {{
            const q = (document.getElementById('catalog-search-input')?.value || '').toLowerCase().trim();
            const rows = document.querySelectorAll('#catalog-table-body tr');
            rows.forEach(r => {{
                const text = r.textContent.toLowerCase();
                r.style.display = text.includes(q) ? '' : 'none';
            }});
        }}

        async function showProductOnTotem(slug, name, price) {{
            try {{
                appendLog(`Proyectando producto '${{slug}}' en pantalla del Tótem ST7789...`);
                const res = await fetch(`/iot/simulate/product?slug=${{encodeURIComponent(slug)}}`, {{
                    method: 'POST',
                    headers: {{ 'X-Device-Token': TOKEN }}
                }});
                const data = await res.json();
                if (data && data.payload) {{
                    handleVisualEventPayload(data.payload, false);
                }}
                appendLog(`Producto '${{name || slug}}' proyectado (${{data.clients_notified}} nodos notificados)`);
                switchTab('simulator');
            }} catch (err) {{
                appendLog(`Error proyectando producto '${{slug}}': ${{err}}`);
            }}
        }}

        function showOrderQrOnTotem(orderUuid, amount) {{
            try {{
                const qrUrl = `/iot/qr-image/${{orderUuid}}?amount=${{encodeURIComponent(amount)}}&token=${{encodeURIComponent(TOKEN)}}`;
                handleVisualEventPayload({{
                    type: 'SHOW_QR',
                    qr_image_url: qrUrl,
                    order_id: orderUuid,
                    amount: amount
                }}, false);
                appendLog(`QR Bancario BNB de la orden ${{orderUuid}} (${{amount}}) proyectado en ST7789`);
                switchTab('simulator');
            }} catch (err) {{
                appendLog(`Error proyectando QR de orden: ${{err}}`);
            }}
        }}

        function connectWs() {{
            try {{
                const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
                ws = new WebSocket(`${{proto}}//${{location.host}}/ws/iot?token=${{encodeURIComponent(TOKEN)}}&role=monitor`);
                ws.binaryType = 'arraybuffer';

                ws.onopen = () => {{
                    wsBadgeEl.textContent = 'Monitor Conectado';
                    wsBadgeEl.className = 'status-pill normal';
                    appendLog('WebSocket conectado al gateway DarkoSync');
                    refreshByokStatus();
                    fetchMetrics();
                }};

                ws.onmessage = (ev) => {{
                    if (typeof ev.data === 'string') {{
                        appendLog(`WS JSON <- ${{ev.data}}`);
                        try {{
                            const parsed = JSON.parse(ev.data);
                            handleVisualEventPayload(parsed, false);
                        }} catch (e) {{}}
                    }} else {{
                        appendLog(`WS PCM  <- Trama binaria de voz (${{ev.data.byteLength}} bytes)`, true);
                        playPcm16Chunk(ev.data);
                    }}
                }};

                ws.onclose = () => {{
                    wsBadgeEl.textContent = 'Desconectado';
                    wsBadgeEl.className = 'status-pill warn';
                    setTimeout(connectWs, 3000);
                }};
            }} catch (e) {{}}
        }}

        // =====================================================================
        // GESTIÓN DE PRODUCTOS, VARIANTES & CLOUDINARY (PHASE 1)
        // =====================================================================
        function showToast(msg, type = 'info') {{
            const toast = document.getElementById('toast-notification');
            const toastMsg = document.getElementById('toast-msg');
            const toastIcon = document.getElementById('toast-icon');
            if (!toast) return;
            if (toastMsg) toastMsg.textContent = msg;
            if (toastIcon) {{
                if (type === 'success') toastIcon.textContent = '✅';
                else if (type === 'error') toastIcon.textContent = '❌';
                else toastIcon.textContent = 'ℹ️';
            }}
            toast.className = 'toast-box show' + (type === 'error' ? ' error' : '');
            setTimeout(() => {{
                toast.className = 'toast-box';
            }}, 3500);
        }}

        function handleNameInput(val) {{
            const slugInput = document.getElementById('prod-form-slug');
            if (slugInput && !slugInput.dataset.manual) {{
                slugInput.value = val.toLowerCase()
                    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
                    .replace(/[^a-z0-9]+/g, "-")
                    .replace(/^-+|-+$/g, "");
            }}
        }}

        function toggleVariantsSection(checked) {{
            const wrap = document.getElementById('variants-section-wrap');
            const btn = document.getElementById('btn-add-variant');
            if (wrap) wrap.style.display = checked ? 'flex' : 'none';
            if (btn) btn.style.display = checked ? 'inline-block' : 'none';
            const list = document.getElementById('variants-list');
            if (checked && list && list.children.length === 0) {{
                addVariantRow();
            }}
        }}

        function formatAttrsForDisplay(attrs) {{
            if (!attrs || typeof attrs !== 'object') return '';
            const entries = Object.entries(attrs);
            if (entries.length === 0) return '';
            return entries.map(([k, v]) => `${{k}}: ${{v}}`).join(', ');
        }}

        function parseDisplayAttrs(str) {{
            if (!str || !str.trim()) return {{}};
            const result = {{}};
            const parts = str.split(',');
            parts.forEach(part => {{
                const idx = part.indexOf(':');
                if (idx > -1) {{
                    const key = part.slice(0, idx).trim().toLowerCase();
                    const val = part.slice(idx + 1).trim();
                    if (key) result[key] = val;
                }} else if (part.trim()) {{
                    result['modelo'] = part.trim();
                }}
            }});
            return result;
        }}

        function handleEditorNameInput(val) {{
            const slugInput = document.getElementById('prod-edit-slug');
            if (slugInput && !slugInput.dataset.manual) {{
                slugInput.value = val.toLowerCase()
                    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
                    .replace(/[^a-z0-9]+/g, "-")
                    .replace(/(^-|-$)+/g, "");
            }}
        }}

        function toggleEditorVariantsSection(checked) {{
            const wrap = document.getElementById('variants-edit-section-wrap');
            const btnAdd = document.getElementById('btn-add-variant-edit');
            const list = document.getElementById('variants-edit-list');
            if (wrap) wrap.style.display = checked ? 'block' : 'none';
            if (btnAdd) btnAdd.style.display = checked ? 'inline-flex' : 'none';
            if (checked && list && list.children.length === 0) {{
                addEditorVariantRow();
            }}
            updateEditorVariantsBadge();
        }}

        function updateEditorVariantsBadge() {{
            const list = document.getElementById('variants-edit-list');
            const badge = document.getElementById('variants-count-badge');
            if (list && badge) {{
                const count = list.children.length;
                badge.textContent = `${{count}} variante${{count === 1 ? '' : 's'}}`;
            }}
        }}

        function addEditorVariantRow(v = null) {{
            const list = document.getElementById('variants-edit-list');
            if (!list) return;
            const vid = (v && v.id) ? v.id : '';
            const sku = (v && v.sku) ? v.sku : '';
            const stock = (v && v.stock !== undefined) ? v.stock : 10;
            const price = (v && v.price !== null && v.price !== undefined) ? v.price : '';
            const attrsStr = v ? formatAttrsForDisplay(v.variant_attributes) : '';

            const row = document.createElement('div');
            row.className = 'variant-item';
            row.dataset.variantId = vid;
            row.innerHTML = `
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">SKU / Código</label>
                    <input type="text" class="form-input var-sku" placeholder="Ej: SKU-01" value="${{sku}}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Stock Disp.</label>
                    <input type="number" class="form-input var-stock" placeholder="10" value="${{stock}}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Precio Var. (Bs.)</label>
                    <input type="number" step="0.01" class="form-input var-price" placeholder="Base" value="${{price}}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Atributos (Color, Talla, Modelo)</label>
                    <input type="text" class="form-input var-attrs" placeholder="Color: Negro, Talla: M" value="${{attrsStr}}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; align-items:flex-end;">
                    <button type="button" class="btn-table-sm btn-delete" onclick="removeEditorVariantRow(this)" style="padding:7px 10px;" title="Eliminar Variante">🗑️</button>
                </div>
            `;
            list.appendChild(row);
            updateEditorVariantsBadge();
        }}

        function removeEditorVariantRow(btn) {{
            const item = btn.closest('.variant-item');
            if (item) {{
                item.remove();
                updateEditorVariantsBadge();
            }}
        }}

        async function openProductEditor(productId = null) {{
            const form = document.getElementById('product-editor-form');
            if (form) form.reset();

            const breadcrumbLabel = document.getElementById('editor-breadcrumb-label');
            const statusPill = document.getElementById('editor-status-pill');
            const prodIdInput = document.getElementById('prod-edit-id');
            const slugInput = document.getElementById('prod-edit-slug');
            const previewImg = document.getElementById('prod-edit-img-preview');
            const variantsList = document.getElementById('variants-edit-list');
            const hasVariantsCheckbox = document.getElementById('prod-edit-has-variants');
            const uploadStatus = document.getElementById('prod-edit-upload-status');
            const ragBadge = document.getElementById('prod-edit-rag-badge');

            if (slugInput) delete slugInput.dataset.manual;
            if (variantsList) variantsList.innerHTML = '';
            if (uploadStatus) uploadStatus.textContent = 'Preset unsigned: gymcontrol_unsigned';
            if (previewImg) previewImg.src = `/iot/product-image/catalogo-general?token=${{encodeURIComponent(TOKEN)}}`;

            if (slugInput) {{
                slugInput.oninput = () => {{ slugInput.dataset.manual = 'true'; }};
            }}

            if (productId && productId !== 'new') {{
                if (breadcrumbLabel) breadcrumbLabel.textContent = `Editar Producto #${{productId}}`;
                if (statusPill) {{
                    statusPill.textContent = `ID #${{productId}}`;
                    statusPill.className = 'badge-rag-synced';
                }}
                if (prodIdInput) prodIdInput.value = productId;

                try {{
                    const res = await fetch(`/api/admin/products/${{productId}}?token=${{encodeURIComponent(TOKEN)}}`);
                    if (!res.ok) throw new Error(`HTTP ${{res.status}}`);
                    const data = await res.json();
                    const prod = data.product;

                    if (breadcrumbLabel) breadcrumbLabel.textContent = `Editar: ${{prod.nombre}}`;
                    document.getElementById('prod-edit-nombre').value = prod.nombre || '';
                    document.getElementById('prod-edit-slug').value = prod.slug || '';
                    if (slugInput) slugInput.dataset.manual = 'true';
                    document.getElementById('prod-edit-precio').value = prod.precio !== undefined ? prod.precio : '';
                    document.getElementById('prod-edit-categoria').value = prod.categoria || 'General';
                    document.getElementById('prod-edit-marca').value = prod.marca || '';
                    document.getElementById('prod-edit-descripcion').value = prod.descripcion || '';
                    document.getElementById('prod-edit-image-url').value = prod.image_url || '';

                    if (prod.image_url && previewImg) {{
                        previewImg.src = prod.image_url;
                    }} else if (previewImg && prod.slug) {{
                        previewImg.src = `/iot/product-image/${{prod.slug}}?token=${{encodeURIComponent(TOKEN)}}`;
                    }}

                    if (ragBadge) {{
                        if (prod.is_rag_synced) {{
                            ragBadge.className = 'badge-rag-synced';
                            ragBadge.textContent = '✔ Vectorizado en bot_rag_db';
                        }} else {{
                            ragBadge.className = 'badge-rag-pending';
                            ragBadge.textContent = '⏳ Pendiente de Sync';
                        }}
                    }}

                    if (prod.has_variants && hasVariantsCheckbox) {{
                        hasVariantsCheckbox.checked = true;
                        toggleEditorVariantsSection(true);
                        if (prod.variants && prod.variants.length > 0) {{
                            prod.variants.forEach(v => addEditorVariantRow(v));
                        }} else {{
                            addEditorVariantRow();
                        }}
                    }} else if (hasVariantsCheckbox) {{
                        hasVariantsCheckbox.checked = false;
                        toggleEditorVariantsSection(false);
                    }}
                }} catch (err) {{
                    showToast(`Error cargando producto #${{productId}}: ${{err.message}}`, 'error');
                }}

                if (history.replaceState) {{
                    const newUrl = window.location.pathname + `?tab=product-edit&id=${{productId}}`;
                    window.history.replaceState({{ path: newUrl }}, '', newUrl);
                }}
            }} else {{
                if (breadcrumbLabel) breadcrumbLabel.textContent = 'Nuevo Producto';
                if (statusPill) {{
                    statusPill.textContent = 'Nuevo Producto';
                    statusPill.className = 'badge-rag-pending';
                }}
                if (prodIdInput) prodIdInput.value = '';
                if (hasVariantsCheckbox) {{
                    hasVariantsCheckbox.checked = false;
                    toggleEditorVariantsSection(false);
                }}
                if (ragBadge) {{
                    ragBadge.className = 'badge-rag-pending';
                    ragBadge.textContent = '⏳ No indexado (Guardar para vectorizar)';
                }}
                if (history.replaceState) {{
                    const newUrl = window.location.pathname + '?tab=product-edit&id=new';
                    window.history.replaceState({{ path: newUrl }}, '', newUrl);
                }}
            }}

            switchTab('product-edit');
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}

        function openProductModal(productId = null) {{
            openProductEditor(productId);
        }}

        function closeProductModal() {{
            switchTab('products');
        }}

        async function uploadEditorImageToCloudinary(fileInput) {{
            const file = fileInput.files && fileInput.files[0];
            if (!file) return;

            const statusEl = document.getElementById('prod-edit-upload-status');
            const previewEl = document.getElementById('prod-edit-img-preview');
            const urlInput = document.getElementById('prod-edit-image-url');

            try {{
                if (statusEl) statusEl.textContent = '⏳ Subiendo a Cloudinary...';

                let cloudName = 'dikmdnsxy';
                let uploadPreset = 'gymcontrol_unsigned';
                try {{
                    const cfgRes = await fetch(`/api/admin/cloudinary-config?token=${{encodeURIComponent(TOKEN)}}`);
                    if (cfgRes.ok) {{
                        const cfgData = await cfgRes.json();
                        if (cfgData.cloud_name) cloudName = cfgData.cloud_name;
                        if (cfgData.upload_preset) uploadPreset = cfgData.upload_preset;
                    }}
                }} catch (e) {{}}

                const formData = new FormData();
                formData.append('file', file);
                formData.append('upload_preset', uploadPreset);

                const cRes = await fetch(`https://api.cloudinary.com/v1_1/${{cloudName}}/image/upload`, {{
                    method: 'POST',
                    body: formData
                }});

                if (!cRes.ok) {{
                    const errData = await cRes.json().catch(() => ({{}}));
                    throw new Error(errData.error?.message || `HTTP ${{cRes.status}}`);
                }}

                const cData = await cRes.json();
                const secureUrl = cData.secure_url;

                if (urlInput) urlInput.value = secureUrl;
                if (previewEl) previewEl.src = secureUrl;
                if (statusEl) statusEl.textContent = '✅ Subida completada a Cloudinary';
                showToast('Foto subida a Cloudinary exitosamente', 'success');
            }} catch (err) {{
                if (statusEl) statusEl.textContent = '❌ Error al subir imagen';
                showToast(`Fallo en subida a Cloudinary: ${{err.message}}`, 'error');
            }}
        }}

        async function testCurrentEditorProductOnTotem() {{
            const slug = (document.getElementById('prod-edit-slug')?.value || '').trim();
            const name = (document.getElementById('prod-edit-nombre')?.value || '').trim();
            const price = (document.getElementById('prod-edit-precio')?.value || '0.00').trim();

            if (!slug) {{
                showToast('Primero ingresa un nombre o slug para proyectar el producto', 'error');
                return;
            }}
            showProductOnTotem(slug, name, price);
        }}

        async function syncEditorProductRAG() {{
            const prodId = document.getElementById('prod-edit-id')?.value;
            const name = document.getElementById('prod-edit-nombre')?.value || 'Producto';
            if (!prodId) {{
                showToast('Primero debes guardar el producto para asignarle un ID antes de sincronizarlo', 'info');
                return;
            }}
            const ragBadge = document.getElementById('prod-edit-rag-badge');
            try {{
                showToast(`Sincronizando "${{name}}" con bot_rag_db...`, 'info');
                const res = await fetch(`/api/admin/products/${{prodId}}/sync-rag?token=${{encodeURIComponent(TOKEN)}}`, {{
                    method: 'POST'
                }});
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${{res.status}}`);

                if (ragBadge) {{
                    ragBadge.className = 'badge-rag-synced';
                    ragBadge.textContent = '✔ Vectorizado en bot_rag_db';
                }}
                showToast(`Vectores semánticos actualizados para "${{name}}"`, 'success');
                fetchMetrics();
            }} catch (err) {{
                showToast(`Error sincronizando RAG: ${{err.message}}`, 'error');
            }}
        }}

        async function handleProductEditorSubmit(e) {{
            e.preventDefault();
            const spinners = document.querySelectorAll('.save-spinner');
            const labels = document.querySelectorAll('.save-btn-label');
            const btns = [document.getElementById('btn-save-product-top'), document.getElementById('btn-save-product-bottom')];

            const prodId = document.getElementById('prod-edit-id').value;
            const nombre = document.getElementById('prod-edit-nombre').value.trim();
            const slug = document.getElementById('prod-edit-slug').value.trim();
            const precio = parseFloat(document.getElementById('prod-edit-precio').value) || 0.0;
            const categoria = document.getElementById('prod-edit-categoria').value.trim() || 'General';
            const marca = document.getElementById('prod-edit-marca').value.trim();
            const descripcion = document.getElementById('prod-edit-descripcion').value.trim();
            const image_url = document.getElementById('prod-edit-image-url').value.trim();
            const has_variants = document.getElementById('prod-edit-has-variants').checked;

            const variants = [];
            if (has_variants) {{
                const rows = document.querySelectorAll('#variants-edit-list .variant-item');
                rows.forEach(r => {{
                    const vid = r.dataset.variantId ? parseInt(r.dataset.variantId) : null;
                    const sku = r.querySelector('.var-sku')?.value.trim() || null;
                    const stock = parseInt(r.querySelector('.var-stock')?.value) || 0;
                    const priceVal = r.querySelector('.var-price')?.value;
                    const price = priceVal !== '' && !isNaN(parseFloat(priceVal)) ? parseFloat(priceVal) : null;
                    const attrsStr = r.querySelector('.var-attrs')?.value.trim() || '';
                    const v_attrs = parseDisplayAttrs(attrsStr);

                    variants.push({{
                        id: vid,
                        sku: sku,
                        stock: stock,
                        price: price,
                        variant_attributes: v_attrs
                    }});
                }});
            }}

            const payload = {{
                nombre: nombre,
                slug: slug,
                precio: precio,
                categoria: categoria,
                marca: marca,
                descripcion: descripcion,
                image_url: image_url || null,
                has_variants: has_variants,
                variants: variants
            }};

            try {{
                btns.forEach(b => {{ if (b) b.disabled = true; }});
                spinners.forEach(s => s.style.display = 'inline-block');
                labels.forEach(l => l.textContent = 'Guardando & Sincronizando RAG...');

                const url = prodId
                    ? `/api/admin/products/${{prodId}}?token=${{encodeURIComponent(TOKEN)}}`
                    : `/api/admin/products?token=${{encodeURIComponent(TOKEN)}}`;
                const method = prodId ? 'PUT' : 'POST';

                const res = await fetch(url, {{
                    method: method,
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify(payload)
                }});

                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${{res.status}}`);

                showToast(data.message || 'Producto guardado y vectorizado en RAG', 'success');
                fetchMetrics();
                switchTab('products');
            }} catch (err) {{
                showToast(`Error al guardar: ${{err.message}}`, 'error');
            }} finally {{
                btns.forEach(b => {{ if (b) b.disabled = false; }});
                spinners.forEach(s => s.style.display = 'none');
                labels.forEach(l => l.textContent = '💾 Guardar Cambios & Sincronizar RAG');
            }}
        }}

        async function deleteProductAction(productId, productName) {{
            if (!confirm(`¿Estás seguro de eliminar el producto "${{productName}}" (ID #${{productId}})? Se eliminarán sus variantes y sus vectores en RAG.`)) {{
                return;
            }}

            try {{
                const res = await fetch(`/api/admin/products/${{productId}}?token=${{encodeURIComponent(TOKEN)}}`, {{
                    method: 'DELETE'
                }});
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${{res.status}}`);

                showToast(data.message || 'Producto eliminado', 'success');
                fetchMetrics();
            }} catch (err) {{
                showToast(`Error eliminando producto: ${{err.message}}`, 'error');
            }}
        }}

        async function syncProductRAGAction(productId, productName) {{
            try {{
                showToast(`Sincronizando "${{productName}}" con bot_rag_db...`, 'info');
                const res = await fetch(`/api/admin/products/${{productId}}/sync-rag?token=${{encodeURIComponent(TOKEN)}}`, {{
                    method: 'POST'
                }});
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${{res.status}}`);

                showToast(`Vectores semánticos actualizados para "${{productName}}"`, 'success');
                fetchMetrics();
            }} catch (err) {{
                showToast(`Error sincronizando RAG: ${{err.message}}`, 'error');
            }}
        }}

        // Revisar parámetro ?tab=... en la URL
        const urlParams = new URLSearchParams(window.location.search);
        const requestedTab = urlParams.get('tab');
        const requestedId = urlParams.get('id');
        if (requestedTab === 'product-edit') {{
            openProductEditor(requestedId && requestedId !== 'new' ? requestedId : null);
        }} else if (requestedTab && ['simulator', 'devices', 'sales', 'products', 'alerts'].includes(requestedTab)) {{
            switchTab(requestedTab);
        }}

        updateMuteButtonUi();
        fetchMetrics();
        connectWs();
        refreshByokStatus();
        setInterval(fetchMetrics, 8000);
    </script>

    <!-- TOAST NOTIFICATION FLOATING CONTAINER -->
    <div id="toast-notification" class="toast-box">
        <span id="toast-icon" style="font-size: 1.2rem;">✅</span>
        <span id="toast-msg">Notificación</span>
    </div>
</body>
</html>"""


def get_darkosync_login_html(error_message: str | None = None) -> str:
    """
    Retorna el HTML5 de la pantalla de Login con diseño DarkoSync (Negro carbón y verde esmeralda).
    """
    error_html = ""
    if error_message:
        error_html = f"""
        <div style="background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.3); color: #f87171; padding: 12px 14px; border-radius: 10px; font-size: 13px; margin-bottom: 20px; display: flex; align-items: center; gap: 10px;">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            <span>{error_message}</span>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Acceso — DarkoSync IoT</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-base: #070a0e;
            --bg-card: #0e151c;
            --border: #18232d;
            --primary: #00e575;
            --primary-glow: rgba(0, 229, 117, 0.25);
            --text-main: #f8fafc;
            --text-muted: #8496a7;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', sans-serif; }}
        body {{
            background: var(--bg-base);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            background-image: 
                radial-gradient(ellipse 600px 400px at 50% 20%, rgba(0, 229, 117, 0.06), transparent),
                linear-gradient(to bottom, #070a0e, #0a0f16);
        }}
        .login-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            width: 100%;
            max-width: 420px;
            border-radius: 18px;
            padding: 36px 32px;
            box-shadow: 0 24px 50px rgba(0,0,0,0.5), 0 0 40px rgba(0, 229, 117, 0.04);
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 24px;
        }}
        .brand-icon {{
            width: 40px;
            height: 40px;
            background: linear-gradient(135deg, rgba(0, 229, 117, 0.2), rgba(0, 229, 117, 0.05));
            border: 1px solid rgba(0, 229, 117, 0.4);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--primary);
        }}
        .brand-name {{
            font-size: 20px;
            font-weight: 800;
            letter-spacing: -0.5px;
            color: #fff;
        }}
        .brand-badge {{
            font-size: 11px;
            font-weight: 700;
            color: var(--primary);
            background: rgba(0, 229, 117, 0.12);
            padding: 3px 8px;
            border-radius: 6px;
            letter-spacing: 0.5px;
        }}
        .title {{
            font-size: 18px;
            font-weight: 700;
            margin-bottom: 8px;
            color: #fff;
        }}
        .subtitle {{
            font-size: 13px;
            color: var(--text-muted);
            margin-bottom: 24px;
            line-height: 1.5;
        }}
        .form-group {{
            margin-bottom: 18px;
        }}
        .form-label {{
            display: block;
            font-size: 12px;
            font-weight: 600;
            color: var(--text-muted);
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .form-input {{
            width: 100%;
            background: #080c10;
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 12px 14px;
            color: #fff;
            font-size: 14px;
            outline: none;
            transition: all 0.2s ease;
        }}
        .form-input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 0 3px var(--primary-glow);
        }}
        .btn-submit {{
            width: 100%;
            background: linear-gradient(135deg, #00e575, #059669);
            color: #070a0e;
            border: none;
            border-radius: 10px;
            padding: 14px;
            font-size: 14px;
            font-weight: 800;
            cursor: pointer;
            transition: all 0.2s ease;
            margin-top: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }}
        .btn-submit:hover {{
            box-shadow: 0 0 20px rgba(0, 229, 117, 0.4);
            transform: translateY(-1px);
        }}
        .footer-note {{
            margin-top: 24px;
            text-align: center;
            font-size: 12px;
            color: #4b5d6e;
        }}
    </style>
</head>
<body>
    <div class="login-card">
        <div class="brand">
            <div class="brand-icon">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
            </div>
            <div>
                <span class="brand-name">DarkoSync</span>
                <span class="brand-badge">IoT</span>
            </div>
        </div>

        <h1 class="title">Iniciar Sesión</h1>
        <p class="subtitle">Acceso seguro a la Consola de Control, Métricas de Venta y Telemetría de Tótems.</p>

        {error_html}

        <form method="POST" action="/iot/login">
            <div class="form-group">
                <label class="form-label" for="username">Usuario</label>
                <input class="form-input" type="text" id="username" name="username" placeholder="admin" required autofocus autocomplete="username">
            </div>
            <div class="form-group">
                <label class="form-label" for="password">Contraseña o Token</label>
                <input class="form-input" type="password" id="password" name="password" placeholder="••••••••••••" required autocomplete="current-password">
            </div>
            <button type="submit" class="btn-submit">
                <span>Ingresar al Panel</span>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>
            </button>
        </form>

        <p class="footer-note">Protegido por Traefik Reverse Proxy & Cookie de Sesión Cifrada.</p>
    </div>
</body>
</html>"""
