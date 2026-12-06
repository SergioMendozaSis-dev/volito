from functools import lru_cache
from pathlib import Path


_DASHBOARD_TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "dashboard.html"


@lru_cache(maxsize=1)
def _read_dashboard_template() -> str:
    return _DASHBOARD_TEMPLATE.read_text(encoding="utf-8")


def get_darkosync_dashboard_html(token: str | None = None) -> str:
    """Return the dashboard markup; authentication is handled by the session cookie.

    ``token`` remains optional for compatibility with existing callers, but is
    intentionally ignored so device credentials are never embedded in HTML.
    """
    return _read_dashboard_template()


def get_darkosync_login_html(error_message: str | None = None) -> str:
    """
    Retorna el HTML5 de la pantalla de Login con diseño DarkoSync (Negro carbón y verde esmeralda).
    """
    from html import escape

    safe_error_message = escape(error_message, quote=True) if error_message else ""
    error_html = f"""
        <div id="login-error" class="login-error" role="alert" aria-live="polite" hidden>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            <span>{safe_error_message}</span>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Acceso — DarkoSync IoT</title>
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
        .footer-note a {{ color: var(--primary); text-decoration: none; }}
        .footer-note a:hover {{ text-decoration: underline; }}
        .login-error {{
            background: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #f87171;
            padding: 12px 14px;
            border-radius: 10px;
            font-size: 13px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .login-error[hidden] {{ display: none; }}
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
            <input type="hidden" name="csrf_token" value="__CSRF_TOKEN__">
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

        <p class="footer-note">Protegido por sesión firmada y controles de origen. <a href="/iot/privacy">Política de privacidad</a></p>
    </div>
    <script src="/static/js/dashboard-security.js" defer></script>
</body>
</html>"""
