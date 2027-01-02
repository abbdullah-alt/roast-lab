import os
import re
import time
from html import escape
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv
from schemas import UIAuditResponse, CritiqueItem, RestyleResponse
from static_analyzer import analyze_html_static

_BACKEND_DIR = Path(__file__).resolve().parent
_ROOT_DIR = _BACKEND_DIR.parent
load_dotenv(dotenv_path=_ROOT_DIR / ".env", override=False)
load_dotenv(dotenv_path=_BACKEND_DIR / ".env", override=False)

_CLIENT_CACHE: Dict[str, object] = {}

# Pre-crafted high quality theme palettes
THEMES = {
    "neon_cyberpunk": {
        "name": "Neon Cyberpunk",
        "bg": "linear-gradient(135deg, #090a0f 0%, #150d2a 100%)",
        "card_bg": "rgba(22, 16, 45, 0.9)",
        "card_border": "rgba(244, 114, 182, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#f472b6",
        "accent_gradient": "linear-gradient(135deg, #f472b6 0%, #a855f7 100%)",
        "btn_shadow": "0 8px 25px rgba(244, 114, 182, 0.45)",
        "is_light": False
    },
    "midnight_slate": {
        "name": "Midnight Slate",
        "bg": "linear-gradient(135deg, #0b1120 0%, #172554 100%)",
        "card_bg": "rgba(30, 41, 59, 0.9)",
        "card_border": "rgba(148, 163, 184, 0.3)",
        "text_color": "#ffffff",
        "primary_color": "#38bdf8",
        "accent_gradient": "linear-gradient(135deg, #38bdf8 0%, #818cf8 100%)",
        "btn_shadow": "0 8px 25px rgba(56, 189, 248, 0.45)",
        "is_light": False
    },
    "emerald_terminal": {
        "name": "Emerald Terminal",
        "bg": "linear-gradient(135deg, #041a13 0%, #064e3b 100%)",
        "card_bg": "rgba(6, 44, 34, 0.9)",
        "card_border": "rgba(52, 211, 153, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#34d399",
        "accent_gradient": "linear-gradient(135deg, #34d399 0%, #059669 100%)",
        "btn_shadow": "0 8px 25px rgba(52, 211, 153, 0.45)",
        "is_light": False
    },
    "sunset_crimson": {
        "name": "Sunset Crimson",
        "bg": "linear-gradient(135deg, #180505 0%, #3d0909 100%)",
        "card_bg": "rgba(45, 12, 12, 0.9)",
        "card_border": "rgba(251, 113, 133, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#fb7185",
        "accent_gradient": "linear-gradient(135deg, #fb7185 0%, #ea580c 100%)",
        "btn_shadow": "0 8px 25px rgba(251, 113, 133, 0.45)",
        "is_light": False
    },
    "royal_amethyst": {
        "name": "Royal Amethyst",
        "bg": "linear-gradient(135deg, #130620 0%, #2e0854 100%)",
        "card_bg": "rgba(45, 10, 75, 0.9)",
        "card_border": "rgba(216, 180, 254, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#c084fc",
        "accent_gradient": "linear-gradient(135deg, #c084fc 0%, #a855f7 100%)",
        "btn_shadow": "0 8px 25px rgba(192, 132, 252, 0.45)",
        "is_light": False
    },
    "ocean_abyss": {
        "name": "Ocean Abyss",
        "bg": "linear-gradient(135deg, #021324 0%, #082f49 100%)",
        "card_bg": "rgba(8, 40, 68, 0.9)",
        "card_border": "rgba(56, 189, 248, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#7dd3fc",
        "accent_gradient": "linear-gradient(135deg, #7dd3fc 0%, #0284c7 100%)",
        "btn_shadow": "0 8px 25px rgba(125, 211, 252, 0.45)",
        "is_light": False
    },
    "golden_luxury": {
        "name": "Golden Luxury",
        "bg": "linear-gradient(135deg, #151105 0%, #2d2307 100%)",
        "card_bg": "rgba(38, 30, 10, 0.9)",
        "card_border": "rgba(253, 224, 71, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#fde047",
        "accent_gradient": "linear-gradient(135deg, #fde047 0%, #ca8a04 100%)",
        "btn_shadow": "0 8px 25px rgba(253, 224, 71, 0.45)",
        "btn_text_color": "#0f172a",
        "is_light": False
    },
    "clean_light_minimal": {
        "name": "Clean Light Minimal",
        "bg": "linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)",
        "card_bg": "rgba(255, 255, 255, 0.98)",
        "card_border": "rgba(15, 23, 42, 0.15)",
        "text_color": "#0f172a",
        "primary_color": "#1d4ed8",
        "accent_gradient": "linear-gradient(135deg, #1d4ed8 0%, #4338ca 100%)",
        "btn_shadow": "0 8px 25px rgba(29, 78, 216, 0.35)",
        "is_light": True
    },
    "rose_gold": {
        "name": "Rose Gold",
        "bg": "linear-gradient(135deg, #1c0d15 0%, #3d1425 100%)",
        "card_bg": "rgba(48, 16, 30, 0.9)",
        "card_border": "rgba(253, 164, 175, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#fda4af",
        "accent_gradient": "linear-gradient(135deg, #fda4af 0%, #f43f5e 100%)",
        "btn_shadow": "0 8px 25px rgba(253, 164, 175, 0.45)",
        "is_light": False
    },
    "matrix_monochrome": {
        "name": "Matrix Monochrome",
        "bg": "linear-gradient(135deg, #050505 0%, #111111 100%)",
        "card_bg": "rgba(20, 20, 20, 0.92)",
        "card_border": "rgba(255, 255, 255, 0.3)",
        "text_color": "#ffffff",
        "primary_color": "#f1f5f9",
        "accent_gradient": "linear-gradient(135deg, #ffffff 0%, #94a3b8 100%)",
        "btn_shadow": "0 8px 25px rgba(255, 255, 255, 0.35)",
        "btn_text_color": "#0f172a",
        "is_light": False
    },
    "nordic_frost": {
        "name": "Nordic Frost",
        "bg": "linear-gradient(135deg, #0b1526 0%, #102a45 100%)",
        "card_bg": "rgba(16, 42, 69, 0.9)",
        "card_border": "rgba(34, 211, 238, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#22d3ee",
        "accent_gradient": "linear-gradient(135deg, #22d3ee 0%, #0ea5e9 100%)",
        "btn_shadow": "0 8px 25px rgba(34, 211, 238, 0.45)",
        "btn_text_color": "#0f172a",
        "is_light": False
    },
    "solar_flare": {
        "name": "Solar Flare",
        "bg": "linear-gradient(135deg, #1f0b02 0%, #3d1604 100%)",
        "card_bg": "rgba(48, 19, 6, 0.9)",
        "card_border": "rgba(251, 146, 60, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#fb923c",
        "accent_gradient": "linear-gradient(135deg, #fb923c 0%, #facc15 100%)",
        "btn_shadow": "0 8px 25px rgba(251, 146, 60, 0.45)",
        "is_light": False
    },
    "synthwave_violet": {
        "name": "Synthwave Violet",
        "bg": "linear-gradient(135deg, #180828 0%, #2f0f4e 100%)",
        "card_bg": "rgba(45, 15, 75, 0.9)",
        "card_border": "rgba(232, 121, 249, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#e879f9",
        "accent_gradient": "linear-gradient(135deg, #e879f9 0%, #818cf8 100%)",
        "btn_shadow": "0 8px 25px rgba(232, 121, 249, 0.45)",
        "is_light": False
    },
    "tokyo_night": {
        "name": "Tokyo Night",
        "bg": "linear-gradient(135deg, #13141f 0%, #1a1b2e 100%)",
        "card_bg": "rgba(26, 27, 46, 0.92)",
        "card_border": "rgba(45, 212, 191, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#2dd4bf",
        "accent_gradient": "linear-gradient(135deg, #2dd4bf 0%, #818cf8 100%)",
        "btn_shadow": "0 8px 25px rgba(45, 212, 191, 0.45)",
        "is_light": False
    },
    "bio_lime": {
        "name": "Bio Lime",
        "bg": "linear-gradient(135deg, #071505 0%, #122b0c 100%)",
        "card_bg": "rgba(18, 43, 12, 0.9)",
        "card_border": "rgba(163, 230, 53, 0.4)",
        "text_color": "#ffffff",
        "primary_color": "#a3e635",
        "accent_gradient": "linear-gradient(135deg, #a3e635 0%, #22c55e 100%)",
        "btn_shadow": "0 8px 25px rgba(163, 230, 53, 0.45)",
        "btn_text_color": "#0f172a",
        "is_light": False
    },
    "pastel_lilac": {
        "name": "Pastel Lilac",
        "bg": "linear-gradient(135deg, #faf5ff 0%, #f3e8ff 100%)",
        "card_bg": "rgba(255, 255, 255, 0.98)",
        "card_border": "rgba(139, 92, 246, 0.25)",
        "text_color": "#1e1b4b",
        "primary_color": "#7c3aed",
        "accent_gradient": "linear-gradient(135deg, #7c3aed 0%, #c026d3 100%)",
        "btn_shadow": "0 8px 25px rgba(124, 58, 237, 0.35)",
        "is_light": True
    }
}

def get_theme_palette(theme_key: Optional[str] = "midnight_slate") -> dict:
    if not theme_key or theme_key not in THEMES:
        return THEMES["midnight_slate"]
    return THEMES[theme_key]


_CONTRAST_GUARD_RE = re.compile(
    r'<style\s+id=["\']theme-contrast-guard["\'][^>]*>.*?</style>\s*',
    flags=re.IGNORECASE | re.DOTALL,
)


def enforce_theme_contrast(html: str, palette: dict) -> str:
    """Ensure redesigned HTML has readable text contrast matching the selected improvement theme."""
    if not html or not isinstance(html, str):
        return html

    is_light = bool(palette.get("is_light", False))
    bs_theme = "light" if is_light else "dark"
    text_color = palette.get("text_color", "#0f172a" if is_light else "#ffffff")
    primary_color = palette.get("primary_color", "#1d4ed8" if is_light else "#38bdf8")
    card_border = palette.get("card_border", "rgba(15, 23, 42, 0.15)" if is_light else "rgba(255, 255, 255, 0.16)")
    btn_text = palette.get("btn_text_color", "#ffffff")

    # Remove any previous guard block so restyle/refine stays idempotent
    cleaned = _CONTRAST_GUARD_RE.sub("", html)

    # Set or normalize data-bs-theme on <html>
    if re.search(r"<html\b[^>]*>", cleaned, flags=re.IGNORECASE):
        def _update_html_tag(match: re.Match) -> str:
            tag = match.group(0)
            if re.search(r'\bdata-bs-theme\s*=\s*["\'][^"\']*["\']', tag, flags=re.IGNORECASE):
                return re.sub(
                    r'\bdata-bs-theme\s*=\s*["\'][^"\']*["\']',
                    f'data-bs-theme="{bs_theme}"',
                    tag,
                    count=1,
                    flags=re.IGNORECASE,
                )
            return tag[:-1] + f' data-bs-theme="{bs_theme}">'

        cleaned = re.sub(r"<html\b[^>]*>", _update_html_tag, cleaned, count=1, flags=re.IGNORECASE)

    if is_light:
        guard_css = f"""<style id="theme-contrast-guard">
    :root, [data-bs-theme="light"] {{
      --bs-body-color: {text_color};
      --bs-secondary-color: #334155;
      --bs-tertiary-color: #475569;
      --bs-heading-color: {text_color};
      --bs-emphasis-color: {text_color};
      --bs-link-color: {primary_color};
      --bs-border-color: {card_border};
    }}
    body {{
      color: {text_color};
    }}
    h1, h2, h3, h4, h5, h6 {{
      color: {text_color};
    }}
    :not(.btn):not(.badge):not(.bg-dark):not(.bg-black):not(.bg-primary):not(.bg-secondary):not(.bg-success):not(.bg-danger):not(.bg-info):not(.navbar-dark) > .text-white,
    :not(.btn):not(.badge):not(.bg-dark):not(.bg-black):not(.bg-primary):not(.bg-secondary):not(.bg-success):not(.bg-danger):not(.bg-info):not(.navbar-dark) > .text-light,
    body > .text-white,
    body > .text-light,
    .card:not(.bg-dark):not(.bg-black):not(.bg-primary) .text-white:not(.btn):not(.badge),
    .card:not(.bg-dark):not(.bg-black):not(.bg-primary) .text-light:not(.btn):not(.badge) {{
      color: {text_color} !important;
    }}
    .text-muted, .text-secondary, .text-body-secondary, .form-text {{
      color: #475569 !important;
    }}
    .form-control, .form-select, input:not([type="checkbox"]):not([type="radio"]):not([type="submit"]):not([type="button"]), textarea {{
      color: #0f172a;
    }}
    .form-control::placeholder, input::placeholder, textarea::placeholder {{
      color: rgba(15, 23, 42, 0.52);
    }}
    .btn-primary, .btn-accent, .btn-gradient {{
      color: {btn_text} !important;
    }}
  </style>"""
    else:
        guard_css = f"""<style id="theme-contrast-guard">
    :root, [data-bs-theme="dark"] {{
      --bs-body-color: #f8fafc;
      --bs-body-color-rgb: 248, 250, 252;
      --bs-secondary-color: #cbd5e1;
      --bs-secondary-color-rgb: 203, 213, 225;
      --bs-tertiary-color: #94a3b8;
      --bs-heading-color: #ffffff;
      --bs-emphasis-color: #ffffff;
      --bs-link-color: {primary_color};
      --bs-border-color: {card_border};
    }}
    body {{
      color: #f8fafc;
    }}
    h1, h2, h3, h4, h5, h6 {{
      color: #ffffff;
    }}
    p, li, label, small, td, th, dd, dt, blockquote,
    .card, .card-body, .card-title, .card-text,
    .list-group-item, .form-label, .form-check-label,
    .nav-link, .navbar-brand, .accordion-button {{
      color: #f1f5f9;
    }}
    .bg-white, .bg-white *, .bg-light, .bg-light * {{
      color: #0f172a;
    }}
    .text-muted, .text-secondary, .text-body-secondary, .form-text {{
      color: #cbd5e1 !important;
    }}
    .bg-white .text-muted, .bg-white .text-secondary,
    .bg-light .text-muted, .bg-light .text-secondary {{
      color: #475569 !important;
    }}
    .text-dark:not(.btn):not(.badge),
    .text-black:not(.btn):not(.badge),
    .text-black-50:not(.btn):not(.badge),
    .text-body:not(.btn):not(.badge) {{
      color: #f8fafc !important;
    }}
    .bg-white .text-dark, .bg-white .text-black,
    .bg-light .text-dark, .bg-light .text-black,
    .btn-light, .btn-warning, .btn-info {{
      color: #0f172a !important;
    }}
    .form-control, .form-select, input:not([type="checkbox"]):not([type="radio"]):not([type="submit"]):not([type="button"]), textarea {{
      color: #f8fafc;
    }}
    .form-control::placeholder, input::placeholder, textarea::placeholder {{
      color: rgba(226, 232, 240, 0.65);
    }}
    .bg-white .form-control, .bg-light .form-control {{
      color: #0f172a;
    }}
    .btn-primary, .btn-accent, .btn-gradient {{
      color: {btn_text} !important;
    }}
  </style>"""

    if re.search(r"</head>", cleaned, flags=re.IGNORECASE):
        return re.sub(r"</head>", guard_css + "\n</head>", cleaned, count=1, flags=re.IGNORECASE)
    return guard_css + "\n" + cleaned

def generate_form_redesign(t: dict) -> str:
    is_light = t.get("is_light", False)
    btn_text = t.get("btn_text_color", "#ffffff")
    input_bg = "rgba(0,0,0,0.06)" if is_light else "rgba(15, 23, 42, 0.6)"
    input_border = "rgba(0,0,0,0.15)" if is_light else "rgba(255, 255, 255, 0.15)"
    input_text = "#0f172a" if is_light else "#f8fafc"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Modernized Registration</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
  <style>
    body {{
      background: {t['bg']};
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: system-ui, -apple-system, sans-serif;
      padding: 2rem 1rem;
      color: {t['text_color']};
      overflow-x: hidden;
    }}
    h1, h2, h3, h4, h5, h6 {{
      color: {t['text_color']} !important;
    }}
    .card-redesign {{
      background: {t['card_bg']};
      border: 1px solid {t['card_border']};
      backdrop-filter: blur(16px);
      border-radius: 1.25rem;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.6);
      color: {t['text_color']};
    }}
    .form-label {{
      color: {t['text_color']} !important;
      font-weight: 600;
      opacity: 0.95;
    }}
    .form-control {{
      background: {input_bg};
      border: 1px solid {input_border};
      color: {input_text};
      padding: 0.75rem 1rem;
      font-size: 16px;
    }}
    .form-control::placeholder {{
      color: {'rgba(15, 23, 42, 0.45)' if is_light else 'rgba(226, 232, 240, 0.5)'};
    }}
    .form-control:focus {{
      background: {input_bg};
      border-color: {t['primary_color']};
      color: {input_text};
      box-shadow: 0 0 0 0.25rem rgba(56, 189, 248, 0.25);
    }}
    .btn-gradient {{
      background: {t['accent_gradient']};
      color: {btn_text} !important;
      border: none;
      padding: 0.8rem 1.5rem;
      font-weight: 600;
      border-radius: 0.65rem;
      transition: transform 0.16s ease, opacity 0.2s ease;
      box-shadow: {t['btn_shadow']};
    }}
    .btn-gradient:hover {{
      opacity: 0.95;
      transform: translateY(-2px);
      box-shadow: {t['btn_shadow']};
      color: {btn_text} !important;
    }}
    .theme-highlight-text {{
      color: {t['primary_color']} !important;
      font-weight: 700;
    }}
    .trust-pills {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.5rem;
    }}
    .trust-pill {{
      font-size: 0.75rem;
      padding: 0.25rem 0.65rem;
      border-radius: 999px;
      border: 1px solid {t['card_border']};
      background: {input_bg};
      color: {t['text_color']};
    }}
    @media (max-width: 768px) {{
      body {{
        padding: 1.25rem 0.75rem;
      }}
      .card-redesign {{
        border-radius: 1rem;
      }}
    }}
    @media (max-width: 480px) {{
      body {{
        align-items: flex-start;
        padding: 1rem 0.5rem;
      }}
      .card-redesign {{
        padding: 1.25rem !important;
      }}
      .form-title {{
        font-size: 1.45rem !important;
      }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="row justify-content-center">
      <div class="col-12 col-sm-10 col-md-8 col-lg-5">
        <div class="card card-redesign p-3 p-sm-4 p-md-5">
          <div class="text-center mb-3 mb-sm-4">
            <div class="d-inline-flex p-2 p-sm-3 rounded-circle mb-2 mb-sm-3" style="background: rgba(255,255,255,0.1); color: {t['primary_color']}; border: 1.5px solid {t['primary_color']};">
              <i class="bi bi-shield-check fs-3 fs-sm-2"></i>
            </div>
            <h2 class="fw-bold mb-1 form-title">Create Account</h2>
            <p class="small theme-highlight-text mb-2">Active Theme: {t['name']}</p>
            <div class="trust-pills">
              <span class="trust-pill"><i class="bi bi-lock-fill me-1"></i>256-bit SSL</span>
              <span class="trust-pill"><i class="bi bi-phone me-1"></i>Mobile Ready</span>
            </div>
          </div>
          <form>
            <div class="row g-2 g-sm-3 mb-3">
              <div class="col-12 col-sm-6">
                <label class="form-label small fw-semibold">First Name</label>
                <input type="text" class="form-control" placeholder="Alex" required>
              </div>
              <div class="col-12 col-sm-6">
                <label class="form-label small fw-semibold">Last Name</label>
                <input type="text" class="form-control" placeholder="Taylor" required>
              </div>
            </div>
            <div class="mb-3">
              <label class="form-label small fw-semibold">Email Address</label>
              <input type="email" class="form-control" placeholder="alex@company.com" required>
            </div>
            <div class="mb-4">
              <label class="form-label small fw-semibold">Password</label>
              <input type="password" class="form-control" placeholder="••••••••" required>
            </div>
            <div class="d-grid">
              <button type="button" class="btn btn-gradient">
                Complete Sign Up <i class="bi bi-arrow-right ms-1"></i>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""

def generate_landing_redesign(t: dict) -> str:
    is_light = t.get("is_light", False)
    btn_text = t.get("btn_text_color", "#ffffff")
    badge_bg = "rgba(15, 23, 42, 0.06)" if is_light else "rgba(255, 255, 255, 0.12)"
    outline_btn_cls = "btn-outline-dark" if is_light else "btn-outline-light"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>High Contrast SaaS Landing</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
  <style>
    body {{
      background: {t['bg']};
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: system-ui, -apple-system, sans-serif;
      padding: 2.5rem 1rem;
      color: {t['text_color']};
      overflow-x: hidden;
    }}
    h1, h2, h3, h4, h5, h6 {{
      color: {t['text_color']} !important;
    }}
    .hero-title {{
      font-size: clamp(1.85rem, 4.5vw, 3.25rem);
      line-height: 1.15;
    }}
    .badge-theme {{
      background: {badge_bg} !important;
      border: 1.5px solid {t['primary_color']} !important;
      color: {t['primary_color']} !important;
      padding: 0.4rem 1rem;
      border-radius: 50px;
      font-size: clamp(0.74rem, 2vw, 0.88rem);
      font-weight: 700;
      letter-spacing: 0.3px;
      display: inline-block;
    }}
    .btn-gradient {{
      background: {t['accent_gradient']};
      color: {btn_text} !important;
      border: none;
      padding: 0.8rem 1.75rem;
      font-weight: 600;
      border-radius: 50px;
      transition: transform 0.16s ease, opacity 0.2s ease;
      box-shadow: {t['btn_shadow']};
    }}
    .btn-gradient:hover {{
      transform: translateY(-2px);
      opacity: 0.95;
      color: {btn_text} !important;
    }}
    .feature-card {{
      background: {t['card_bg']};
      border: 1px solid {t['card_border']};
      border-radius: 1rem;
      padding: 1.35rem;
      color: {t['text_color']};
      height: 100%;
    }}
    .text-primary, a {{
      color: {t['primary_color']} !important;
      font-weight: 600;
    }}
    @media (max-width: 576px) {{
      body {{
        align-items: flex-start;
        padding: 1.25rem 0.5rem;
      }}
    }}
  </style>
</head>
<body>
  <div class="container text-center py-3 py-md-5">
    <div class="d-inline-block mb-3">
      <span class="badge-theme"><i class="bi bi-stars me-1"></i> WCAG AAA Accessible • {t['name']}</span>
    </div>
    <h1 class="hero-title fw-bold mb-3">Enterprise Cloud Orchestration</h1>
    <p class="lead mb-4 mx-auto opacity-90" style="max-width: 680px; color: {t['text_color']}; font-size: clamp(0.95rem, 2.2vw, 1.2rem);">Ultra high contrast visual hierarchy with bold typography and responsive readability across desktop, tablet, and mobile.</p>
    <div class="d-grid d-sm-flex justify-content-sm-center gap-2 gap-sm-3 mb-4 mb-md-5">
      <button class="btn btn-gradient">Deploy Production Cluster</button>
      <button class="btn {outline_btn_cls} rounded-pill px-4 py-2">View Live Metrics</button>
    </div>
    <div class="row g-3 g-md-4 justify-content-center text-start">
      <div class="col-12 col-sm-6 col-lg-4">
        <div class="feature-card">
          <i class="bi bi-shield-check fs-3" style="color: {t['primary_color']};"></i>
          <h5 class="fw-bold mt-2">Zero Trust Security</h5>
          <p class="small mb-0 opacity-85" style="color: {t['text_color']};">Automated policy checks and compliance auditing.</p>
        </div>
      </div>
      <div class="col-12 col-sm-6 col-lg-4">
        <div class="feature-card">
          <i class="bi bi-lightning-charge fs-3" style="color: {t['primary_color']};"></i>
          <h5 class="fw-bold mt-2">Edge Routing</h5>
          <p class="small mb-0 opacity-85" style="color: {t['text_color']};">Sub-millisecond latency across 40 worldwide zones.</p>
        </div>
      </div>
      <div class="col-12 col-sm-12 col-lg-4">
        <div class="feature-card">
          <i class="bi bi-phone fs-3" style="color: {t['primary_color']};"></i>
          <h5 class="fw-bold mt-2">Adaptive Layouts</h5>
          <p class="small mb-0 opacity-85" style="color: {t['text_color']};">Reflows cleanly from 3-column desktop to 2-column tablet and 1-column mobile.</p>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""

def generate_navbar_redesign(t: dict) -> str:
    is_light = t.get("is_light", False)
    btn_text = t.get("btn_text_color", "#ffffff")
    nav_text_cls = "text-dark" if is_light else "text-white"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Modern Responsive Navbar & Grid</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
  <style>
    body {{
      background: {t['bg']};
      min-height: 100vh;
      color: {t['text_color']};
      font-family: system-ui, -apple-system, sans-serif;
    }}
    h1, h2, h3, h4, h5, h6 {{
      color: {t['text_color']} !important;
    }}
    .navbar-glass {{
      background: {t['card_bg']};
      backdrop-filter: blur(16px);
      border-bottom: 1px solid {t['card_border']};
    }}
    .btn-gradient {{
      background: {t['accent_gradient']};
      color: {btn_text} !important;
      border: none;
      font-weight: 600;
      border-radius: 50px;
      padding: 0.4rem 1.25rem;
      box-shadow: {t['btn_shadow']};
    }}
    .content-box {{
      background: {t['card_bg']};
      border: 1px solid {t['card_border']};
      border-radius: 1rem;
      padding: 2rem;
      color: {t['text_color']};
    }}
    .text-primary, a {{
      color: {t['primary_color']} !important;
      font-weight: 600;
    }}
  </style>
</head>
<body>
  <nav class="navbar navbar-expand-lg navbar-glass px-lg-5 sticky-top">
    <div class="container-fluid">
      <a class="navbar-brand fw-bold {nav_text_cls} d-flex align-items-center gap-2" href="#">
        <i class="bi bi-grid-fill" style="color: {t['primary_color']};"></i> FluidSaaS
      </a>
      <button class="navbar-toggler border-0 {nav_text_cls}" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
        <i class="bi bi-list fs-2"></i>
      </button>
      <div class="collapse navbar-collapse" id="navMenu">
        <ul class="navbar-nav ms-auto mb-2 mb-lg-0 gap-lg-3">
          <li class="nav-item"><a class="nav-link {nav_text_cls} fw-semibold" href="#">Solutions</a></li>
          <li class="nav-item"><a class="nav-link {nav_text_cls} opacity-85" href="#">Architecture</a></li>
          <li class="nav-item"><a class="nav-link {nav_text_cls} opacity-85" href="#">Pricing</a></li>
          <li class="nav-item"><a class="nav-link {nav_text_cls} opacity-85" href="#">Documentation</a></li>
        </ul>
        <div class="ms-lg-3">
          <button class="btn btn-gradient btn-sm">Sign In</button>
        </div>
      </div>
    </div>
  </nav>

  <div class="container py-3 py-md-5">
    <div class="row g-3 g-md-4">
      <div class="col-12 col-md-6 col-lg-4">
        <div class="content-box h-100 p-3 p-md-4">
          <h5 class="fw-bold mb-2"><i class="bi bi-phone me-2" style="color: {t['primary_color']};"></i>Fully Fluid Mobile View</h5>
          <p class="small opacity-90 mb-0" style="color: {t['text_color']};">Replaced hardcoded 1400px width with responsive Bootstrap grid classes (col-12 col-md-6 col-lg-4). Zero horizontal overflow.</p>
        </div>
      </div>
      <div class="col-12 col-md-6 col-lg-4">
        <div class="content-box h-100 p-3 p-md-4">
          <h5 class="fw-bold mb-2"><i class="bi bi-tablet me-2" style="color: {t['primary_color']};"></i>Tablet Breakpoint Ready</h5>
          <p class="small opacity-90 mb-0" style="color: {t['text_color']};">Adapts smoothly into a balanced 2-column tablet grid at 768px and collapses navigation into an accessible menu drawer.</p>
        </div>
      </div>
      <div class="col-12 col-lg-4">
        <div class="content-box h-100 p-3 p-md-4">
          <h5 class="fw-bold mb-2"><i class="bi bi-palette me-2" style="color: {t['primary_color']};"></i>Active Palette: <span style="color: {t['primary_color']}; font-weight: 700;">{t['name']}</span></h5>
          <p class="small opacity-90 mb-0" style="color: {t['text_color']};">Theme colors update smoothly on the fly without having to re-scan the original layout.</p>
        </div>
      </div>
    </div>
  </div>
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>"""

def get_mock_audit(tone: str = "constructive", html_code: Optional[str] = None, theme_key: str = "midnight_slate") -> UIAuditResponse:
    is_brutal = tone.lower() == "brutal"
    code = html_code or ""
    palette = get_theme_palette(theme_key)

    # Detect preset context from code content
    if "cluttered" in code.lower() or "marquee" in code.lower() or "User Registration" in code:
        critiques = [
            CritiqueItem(
                category="Contrast",
                severity="Critical",
                line_number=4,
                code_snippet="body { background-color: #ff00ea; ... }",
                roast=(
                    "Brother ewww, what is that #ff00ea background? Who let you cook with MS Paint neon? Emotional damage to every eyeball on Earth."
                    if is_brutal else
                    "Background #ff00ea fails WCAG AA/AAA text contrast requirements and causes severe visual strain."
                ),
                fix="Set a high-contrast theme background with at least 4.5:1 text contrast."
            ),
            CritiqueItem(
                category="Hierarchy",
                severity="Critical",
                line_number=14,
                code_snippet="<marquee>*** SIGN UP NOW FOR FREE PRIZES 2008 ***</marquee>",
                roast=(
                    "Ain't no way you unironically shipped a <marquee> tag. Caught in 4K writing HTML like it's 2008—absolute cinema of pain."
                    if is_brutal else
                    "Deprecated <marquee> element and unstyled headings obscure the primary call-to-action and break visual hierarchy."
                ),
                fix="Remove deprecated inline tags; use Bootstrap typography classes like display-5 and text-secondary."
            ),
            CritiqueItem(
                category="Spacing",
                severity="Moderate",
                line_number=5,
                code_snippet=".box { width: 380px; padding: 10px; }",
                roast=(
                    "You packed everything inside 10px padding like a crowded subway. This is a pure spacing skill issue—let your inputs breathe."
                    if is_brutal else
                    "Container padding (10px) and input margins are insufficient, creating visual crowding between form controls."
                ),
                fix="Apply consistent Bootstrap spacing utilities like p-4, mb-3, and py-2 to give elements breathing room."
            ),
            CritiqueItem(
                category="Responsiveness",
                severity="Moderate",
                line_number=8,
                code_snippet="input { width: 90px; margin: 2px; }",
                roast=(
                    "Hardcoding 90px inputs? Bro really said 'mobile users don't deserve rights.' Ratio'd by every phone screen since 2018."
                    if is_brutal else
                    "Fixed 90px input widths prevent responsive scaling and reduce touch-target usability on mobile viewports."
                ),
                fix="Use container or container-fluid with form-control w-100 and responsive row/col grid classes."
            )
        ]
        redesigned_html = generate_form_redesign(palette)
        overall_score = 38
        scores = {"contrast": 25, "hierarchy": 35, "spacing": 40, "responsiveness": 45}

    elif "low" in code.lower() or "minimalist cloud" in code.lower() or "#d0d0d0" in code.lower():
        critiques = [
            CritiqueItem(
                category="Contrast",
                severity="Critical",
                line_number=4,
                code_snippet="body { background-color: #ffffff; color: #d0d0d0; }",
                roast=(
                    "Light gray #d0d0d0 on pure white? Bro really hit 'invisible ink' and called it minimalism. Zero contrast, pure emotional damage."
                    if is_brutal else
                    "Foreground #d0d0d0 on #ffffff yields a 1.5:1 contrast ratio, failing WCAG AA (4.5:1) and rendering body text illegible."
                ),
                fix="Use high-contrast text shades like #0f172a or white text on dark background (#0b0f19)."
            ),
            CritiqueItem(
                category="Hierarchy",
                severity="Critical",
                line_number=6,
                code_snippet="h1 { color: #e0e0e0; font-weight: 200; }",
                roast=(
                    "Weight 200 in #e0e0e0? Your H1 is ghosting the user harder than a bad match. Nobody can see what you're selling."
                    if is_brutal else
                    "Primary headline lacks visual prominence due to thin 200 font weight and insufficient color contrast (#e0e0e0)."
                ),
                fix="Apply fw-bold and display-4 with vibrant primary contrast."
            ),
            CritiqueItem(
                category="Spacing",
                severity="Polish",
                line_number=8,
                code_snippet=".btn { padding: 10px 20px; }",
                roast=(
                    "That button has NPC energy—blending straight into the wall like Homer Simpson backing into the bushes."
                    if is_brutal else
                    "Primary CTA button lacks distinct surface contrast against the surrounding whitespace."
                ),
                fix="Use strong button styling with distinct background colors and hover feedback."
            )
        ]
        redesigned_html = generate_landing_redesign(palette)
        overall_score = 44
        scores = {"contrast": 20, "hierarchy": 42, "spacing": 60, "responsiveness": 55}

    elif "broken" in code.lower() or "1400px" in code.lower() or "nav" in code.lower():
        critiques = [
            CritiqueItem(
                category="Responsiveness",
                severity="Critical",
                line_number=5,
                code_snippet=".nav { width: 1400px; white-space: nowrap; }",
                roast=(
                    "A 1400px fixed navbar? Bro forgot phones exist and got ratio'd by a 390px viewport. Caught in 4K causing horizontal scroll."
                    if is_brutal else
                    "Fixed 1400px navigation width causes horizontal overflow on standard laptops and mobile viewports."
                ),
                fix="Replace fixed pixel widths with Bootstrap's navbar-expand-lg and container-fluid."
            ),
            CritiqueItem(
                category="Hierarchy",
                severity="Moderate",
                line_number=6,
                code_snippet=".nav a { margin-right: 30px; font-size: 16px; }",
                roast=(
                    "Eight equal-weight links lined up like an NPC lobby with zero CTA priority. Who let you cook this header?"
                    if is_brutal else
                    "Eight ungrouped navigation links compete equally without visual hierarchy or a collapsible mobile menu."
                ),
                fix="Collapse links into a hamburger drawer and emphasize the primary sign-in action."
            ),
            CritiqueItem(
                category="Spacing",
                severity="Moderate",
                line_number=8,
                code_snippet=".col { float: left; width: 500px; margin-right: 40px; }",
                roast=(
                    "Using CSS floats in 2026? Brother ewww. Modern Flexbox and Grid exist—stop living in the Stone Age."
                    if is_brutal else
                    "Float-based 500px columns collapse parent containers and break responsive wrapping."
                ),
                fix="Migrate from floats to modern Flexbox / CSS Grid or Bootstrap row/col classes."
            )
        ]
        redesigned_html = generate_navbar_redesign(palette)
        overall_score = 48
        scores = {"contrast": 50, "hierarchy": 45, "spacing": 52, "responsiveness": 28}

    else:
        static_res = analyze_html_static(code)
        static_findings = static_res.get("findings", [])
        if static_findings:
            critiques = [
                CritiqueItem(
                    category=f["category"],
                    severity=f["severity"],
                    line_number=f.get("line_number"),
                    code_snippet=f.get("code_snippet"),
                    roast=(
                        f"{f['roast']} Caught in 4K—fix this skill issue before anyone sees it in prod."
                        if is_brutal else f["roast"]
                    ),
                    fix=f["fix"],
                )
                for f in static_findings
            ]
            penalty = sum(18 if c.severity == "Critical" else 10 for c in critiques)
            overall_score = max(25, 88 - penalty)
            scores = {
                "contrast": 35 if any(c.category == "Contrast" for c in critiques) else 78,
                "hierarchy": 45 if any(c.category == "Hierarchy" for c in critiques) else 76,
                "spacing": 50 if any(c.category == "Spacing" for c in critiques) else 75,
                "responsiveness": 35 if any(c.category == "Responsiveness" for c in critiques) else 78,
            }
        else:
            critiques = [
                CritiqueItem(
                    category="Contrast",
                    severity="Critical",
                    line_number=1,
                    code_snippet=None,
                    roast=(
                        "Brother ewww, this color contrast is an instant WCAG fail. Emotional damage to every user who opens this tab."
                        if is_brutal else
                        "Color contrast ratios fall below WCAG AA accessibility thresholds and require adjustment."
                    ),
                    fix="Adopt a modern curated palette with high contrast ratios."
                ),
                CritiqueItem(
                    category="Hierarchy",
                    severity="Moderate",
                    line_number=None,
                    code_snippet=None,
                    roast=(
                        "Your layout has zero main-character energy—just flat NPC blocks competing for attention. Who let bro cook?"
                        if is_brutal else
                        "Strengthen headline visual weight and primary call-to-action contrast to establish clear hierarchy."
                    ),
                    fix="Use display typography and primary accent buttons."
                )
            ]
            overall_score = 52
            scores = {"contrast": 48, "hierarchy": 50, "spacing": 55, "responsiveness": 55}
        redesigned_html = generate_form_redesign(palette)

    return UIAuditResponse(
        overall_score=overall_score,
        scores=scores,
        critiques=critiques,
        redesigned_html=enforce_theme_contrast(redesigned_html, palette),
        is_mock=True,
        model_used="mock",
    )

def _build_premium_mock_redesign(html_code: Optional[str], palette: dict) -> str:
    """Flagship Level 4 (Premium) mock redesign — unmistakably richer than Level 3.
    Features: floating pill navbar + mobile drawer, multi-layer animated aurora mesh,
    asymmetric Bento grid, mouse-tracking spotlight & 3D-tilt cards, interactive tabs,
    animated KPI count-up, scroll-triggered blur-to-sharp reveals, bespoke inline SVG
    hero artwork & sparkline chart, shimmer CTAs, and multi-column footer."""
    is_light = bool(palette.get("is_light"))
    bg = palette["bg"]
    card_bg = palette["card_bg"]
    text = "#0f172a" if is_light else "#f8fafc"
    muted = "#475569" if is_light else "#cbd5e1"
    accent = palette["primary_color"]
    btn_grad = palette["accent_gradient"]
    btn_txt = palette.get("btn_text_color", "#ffffff")
    surface_2 = "rgba(15, 23, 42, 0.04)" if is_light else "rgba(255, 255, 255, 0.04)"
    border = "rgba(15, 23, 42, 0.12)" if is_light else "rgba(255, 255, 255, 0.12)"
    nav_bg = "rgba(255, 255, 255, 0.78)" if is_light else "rgba(10, 14, 26, 0.72)"
    grid_line = "rgba(15, 23, 42, 0.05)" if is_light else "rgba(255, 255, 255, 0.045)"
    input_bg = "#ffffff" if is_light else "rgba(15, 23, 42, 0.72)"

    lower = (html_code or "").lower()
    if any(k in lower for k in ("navbar", "nav ", "patient", "health", "vital", "clinic", "dashboard")):
        brand = "VitalPulse OS"
        eyebrow = "L4 · PREMIUM EDITION · CLINICAL SUITE"
        headline = "Clinical clarity at 60fps across every screen."
        sub = "Re-architected from an overflowing navigation bar into a flagship, WCAG AAA responsive experience with live telemetry, drawer navigation, and tactile micro-interactions."
        cta_primary = "Launch Live Workspace"
        cta_secondary = "View Architecture"
        nav_links = [("Overview", "#overview"), ("Telemetry", "#showcase"), ("Security", "#bento")]
        form_title = "Quick Patient Check-In"
        f1_label, f1_ph = "Full Name", "Dr. Maya Lin"
        f2_label, f2_ph = "Department ID", "CARDIO-204"
        f3_label, f3_ph = "Priority Email", "maya.lin@hospital.org"
        submit_lbl = "Confirm Priority Slot →"
        kpis = [("99.98", "%", "Platform Uptime"), ("7.8", ":1", "WCAG Contrast"), ("390", "px", "Mobile Zero-Overflow"), ("42", "ms", "Nav Response")]
        tab1 = ("Live Vitals", "Real-time cardiac & SpO2 streams synced into accessible high-contrast cards with zero horizontal scrolling on phones.", "All 14 monitors reporting nominal.")
        tab2 = ("Drawer Nav", "Keyboard-accessible mobile drawer with focus trap, ARIA states, and smooth spring transitions across breakpoints.", "WCAG 2.2 AA/AAA keyboard pass.")
        tab3 = ("Audit Log", "Every change stamped with role-based permissions, encrypted transit, and exportable compliance reports.", "SOC 2 Type II ready pipeline.")
        bento_a = ("Responsive Breakpoints", "Fluid grid automatically collapses 4→2→1 columns with touch-safe 48px targets.")
        bento_b = ("Zero Layout Shift", "Reserved aspect ratios and tabular numerals eliminate jumping metrics on load.")
        bento_c = ("Accessible Contrast", "Engineered foreground/surface pairing keeps every caption effortlessly legible.")
    elif any(k in lower for k in ("saas", "pricing", "landing", "enterprise", "nexus", "cloud", "fintech", "startup", "revenue")):
        brand = "NexusFlow"
        eyebrow = "L4 · PREMIUM EDITION · FLAGSHIP LAUNCH"
        headline = "Turn fragmented revenue into live momentum."
        sub = "A flagship, award-caliber product landing page with animated aurora depth, interactive Bento storytelling, live metric count-ups, and effortless conversion flow."
        cta_primary = "Start Free Trial"
        cta_secondary = "Book Flagship Demo"
        nav_links = [("Platform", "#showcase"), ("Capabilities", "#bento"), ("Access", "#action")]
        form_title = "Request Private Sandbox"
        f1_label, f1_ph = "Work Email", "alex@company.com"
        f2_label, f2_ph = "Company Size", "50–250 employees"
        f3_label, f3_ph = "Primary Goal", "Unified Analytics"
        submit_lbl = "Unlock Instant Sandbox →"
        kpis = [("3.4", "x", "Conversion Lift"), ("98", "/100", "UX Health Score"), ("12", "ms", "Edge TTFB"), ("140", "+", "Global Teams")]
        tab1 = ("Forecasting", "Live cohort modeling with crisp inline SVG sparklines, confidence intervals, and instant scenario toggles.", "+38% forecast accuracy in 30 days.")
        tab2 = ("Automation", "Event-driven billing & Slack workflows replace brittle spreadsheets with auditable one-click rules.", "Saves 14 hrs/week per ops team.")
        tab3 = ("Governance", "Fine-grained RBAC, SSO, and immutable activity trails built straight into every workspace tier.", "Zero-trust session isolation.")
        bento_a = ("Interactive Bento Grid", "Spotlight cards react to cursor position with subtle 3D perspective depth.")
        bento_b = ("Motion Choreography", "Scroll-triggered blur-to-sharp reveals honor prefers-reduced-motion automatically.")
        bento_c = ("Inline SVG Craft", "Crisp vector charts & geometric emblems render razor-sharp on Retina displays.")
    else:
        brand = "CampusOne"
        eyebrow = "L4 · PREMIUM EDITION · FLAGSHIP PORTAL"
        headline = "Next-generation student enrollment, rebuilt."
        sub = "Transformed from a legacy 2008 HTML form into an award-level digital campus experience — featuring animated aurora depth, Bento insights, interactive tabs, and effortless sign-up."
        cta_primary = "Begin Enrollment"
        cta_secondary = "Explore Tracks"
        nav_links = [("Overview", "#showcase"), ("Highlights", "#bento"), ("Enroll", "#action")]
        form_title = "Express Student Registration"
        f1_label, f1_ph = "Full Name", "Ayesha Khan"
        f2_label, f2_ph = "Roll Number", "F2025CS013"
        f3_label, f3_ph = "University Email", "student@university.edu"
        submit_lbl = "Complete Priority Enrollment →"
        kpis = [("96", "/100", "UX Health Score"), ("8.4", ":1", "Contrast Ratio"), ("3400", "+", "Active Students"), ("100", "%", "Mobile Ready")]
        tab1 = ("Course Planner", "Smart prerequisite checks, conflict-free timetables, and instant credit-hour summaries in one unified view.", "Zero scheduling clashes detected.")
        tab2 = ("Financial Aid", "Transparent semester fee breakdowns with deadline alerts and downloadable receipts synced to your account.", "Scholarships auto-matched live.")
        tab3 = ("Campus Access", "Single sign-on for labs, LMS, library portals, and advisor messaging with verified WCAG AAA readability.", "Protected by role-based auth.")
        bento_a = ("3D Spotlight Bento", "Every highlight card responds smoothly to pointer movement with crisp border glow.")
        bento_b = ("Live Enrollment Pulse", "Inline SVG velocity chart visualizes real-time seat availability without heavy libraries.")
        bento_c = ("Inclusive By Design", "Semantic labels, keyboard focus rings, and 16px mobile inputs stop iOS auto-zoom.")

    kpi_html = "".join(
        f'''<div class="l4-kpi reveal">
          <div class="l4-kpi-val"><span class="count-up" data-target="{val}">{val}</span><span class="l4-kpi-suf">{suf}</span></div>
          <div class="l4-kpi-lbl">{lbl}</div>
        </div>'''
        for val, suf, lbl in kpis
    )

    nav_html = "".join(f'<a href="{href}">{label}</a>' for label, href in nav_links)

    return f"""<!DOCTYPE html>
<html lang="en" data-bs-theme="{'light' if is_light else 'dark'}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{brand} — Level 4 Premium Edition</title>
  <style>
    :root {{
      --bg: {bg};
      --card: {card_bg};
      --surface2: {surface_2};
      --text: {text};
      --muted: {muted};
      --accent: {accent};
      --grad: {btn_grad};
      --btn-txt: {btn_txt};
      --border: {border};
      --nav-bg: {nav_bg};
      --grid-line: {grid_line};
      --input-bg: {input_bg};
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
      overflow-x: hidden;
      min-height: 100vh;
      line-height: 1.55;
    }}
    /* Multi-layer Animated Aurora Mesh + Architectural Grid */
    .aurora-bg {{
      position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;
      background-image: linear-gradient(to right, var(--grid-line) 1px, transparent 1px),
                        linear-gradient(to bottom, var(--grid-line) 1px, transparent 1px);
      background-size: 48px 48px;
    }}
    .orb {{
      position: absolute; border-radius: 999px; filter: blur(90px); opacity: {'0.26' if is_light else '0.32'};
      animation: drift 16s ease-in-out infinite alternate;
    }}
    .orb-1 {{ width: 520px; height: 520px; top: -140px; left: -120px; background: var(--accent); }}
    .orb-2 {{ width: 460px; height: 460px; bottom: -160px; right: -100px; background: #6366f1; animation-delay: -5s; }}
    .orb-3 {{ width: 320px; height: 320px; top: 38%; left: 46%; background: #ec4899; opacity: {'0.14' if is_light else '0.18'}; animation-delay: -9s; }}
    @keyframes drift {{
      0% {{ transform: translate3d(0, 0, 0) scale(1); }}
      100% {{ transform: translate3d(42px, -30px, 0) scale(1.12); }}
    }}
    .page {{ position: relative; z-index: 1; max-width: 1160px; margin: 0 auto; padding: 20px 24px 64px; }}

    /* Floating Frosted Pill Navbar */
    .pill-nav {{
      position: sticky; top: 14px; z-index: 50;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
      padding: 10px 14px 10px 18px;
      background: var(--nav-bg);
      border: 1px solid var(--border);
      border-radius: 999px;
      backdrop-filter: blur(18px);
      box-shadow: 0 20px 50px -24px rgba(0, 0, 0, 0.55);
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; font-weight: 800; letter-spacing: -0.02em; color: var(--text); text-decoration: none; }}
    .nav-links {{ display: flex; gap: 6px; }}
    .nav-links a {{
      color: var(--muted); text-decoration: none; font-size: 13px; font-weight: 600;
      padding: 7px 14px; border-radius: 999px; transition: color .2s, background .2s;
    }}
    .nav-links a:hover {{ color: var(--text); background: var(--surface2); }}
    .menu-btn {{
      display: none; background: var(--surface2); color: var(--text); border: 1px solid var(--border);
      border-radius: 999px; padding: 7px 12px; font-size: 13px; font-weight: 700; cursor: pointer;
    }}
    .mobile-drawer {{
      display: none; margin-top: 10px; padding: 12px; border-radius: 20px;
      background: var(--nav-bg); border: 1px solid var(--border); backdrop-filter: blur(18px);
    }}
    .mobile-drawer.open {{ display: flex; flex-direction: column; gap: 6px; }}
    .mobile-drawer a {{ color: var(--text); text-decoration: none; padding: 10px 14px; border-radius: 12px; font-weight: 600; }}
    .mobile-drawer a:hover {{ background: var(--surface2); }}

    /* Signature Shimmer Button */
    .btn-shimmer {{
      position: relative; overflow: hidden; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: var(--grad); color: var(--btn-txt); border: none; border-radius: 999px;
      padding: 12px 24px; font-weight: 700; font-size: 14px; cursor: pointer; text-decoration: none;
      box-shadow: 0 12px 32px -12px var(--accent);
      transition: transform .18s ease, box-shadow .18s ease;
    }}
    .btn-shimmer::after {{
      content: ""; position: absolute; inset: 0;
      background: linear-gradient(110deg, transparent 25%, rgba(255,255,255,0.42) 50%, transparent 75%);
      transform: translateX(-120%); transition: transform .65s ease;
    }}
    .btn-shimmer:hover {{ transform: translateY(-2px); }}
    .btn-shimmer:hover::after {{ transform: translateX(120%); }}
    .btn-shimmer:active {{ transform: scale(0.97); }}
    .btn-ghost {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      background: var(--surface2); color: var(--text); border: 1px solid var(--border);
      border-radius: 999px; padding: 12px 22px; font-weight: 600; font-size: 14px;
      text-decoration: none; transition: border-color .2s, transform .18s;
    }}
    .btn-ghost:hover {{ border-color: var(--accent); transform: translateY(-2px); }}

    /* Hero + Badge */
    .hero {{
      display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 36px; align-items: center;
      padding: 64px 0 36px;
    }}
    .l4-badge {{
      display: inline-flex; align-items: center; gap: 9px;
      padding: 6px 14px; border-radius: 999px; font-size: 11px; font-weight: 800; letter-spacing: 0.08em;
      background: var(--surface2); color: var(--accent); border: 1px solid var(--accent);
      box-shadow: 0 0 24px -8px var(--accent);
    }}
    .pulse-dot {{
      width: 8px; height: 8px; border-radius: 999px; background: var(--accent);
      box-shadow: 0 0 0 0 var(--accent); animation: pulse 2s infinite;
    }}
    @keyframes pulse {{
      0% {{ box-shadow: 0 0 0 0 var(--accent); opacity: 1; }}
      70% {{ box-shadow: 0 0 0 10px transparent; opacity: 0.7; }}
      100% {{ box-shadow: 0 0 0 0 transparent; opacity: 1; }}
    }}
    h1 {{
      font-size: clamp(34px, 5.2vw, 58px); line-height: 1.05; letter-spacing: -0.035em;
      margin: 20px 0 18px; font-weight: 850;
    }}
    .hero-sub {{ font-size: clamp(15px, 1.8vw, 18px); color: var(--muted); max-width: 560px; margin: 0 0 28px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 12px; }}

    /* Spotlight 3D-Tilt Glass Cards */
    .tilt-card {{
      position: relative; overflow: hidden;
      background: var(--card); border: 1px solid var(--border); border-radius: 24px; padding: 26px;
      backdrop-filter: blur(16px);
      transition: transform .16s ease-out, border-color .2s ease;
      transform-style: preserve-3d;
    }}
    .tilt-card::before {{
      content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity .25s;
      background: radial-gradient(320px circle at var(--mx, 50%) var(--my, 50%), color-mix(in srgb, var(--accent) 26%, transparent), transparent 60%);
    }}
    .tilt-card:hover {{ border-color: var(--accent); }}
    .tilt-card:hover::before {{ opacity: 1; }}
    .tilt-card > * {{ position: relative; z-index: 1; }}

    /* Hero Form Card */
    .form-title {{ font-size: 20px; font-weight: 800; margin: 0 0 4px; letter-spacing: -0.02em; }}
    .form-sub {{ font-size: 13px; color: var(--muted); margin: 0 0 18px; }}
    .field {{ margin-bottom: 14px; }}
    .field label {{ display: block; font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 6px; }}
    .field input {{
      width: 100%; padding: 11px 14px; border-radius: 12px; font-size: 16px;
      background: var(--input-bg); color: var(--text); border: 1px solid var(--border);
      outline: none; transition: border-color .2s, box-shadow .2s;
    }}
    .field input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 24%, transparent); }}
    .form-toast {{
      display: none; margin-top: 12px; padding: 10px 12px; border-radius: 12px; font-size: 13px; font-weight: 600;
      background: var(--surface2); border: 1px solid var(--accent); color: var(--accent);
    }}
    .form-toast.show {{ display: block; }}

    /* KPI Strip */
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 28px 0 42px;
    }}
    .l4-kpi {{
      padding: 20px 22px; border-radius: 20px; background: var(--card); border: 1px solid var(--border);
      backdrop-filter: blur(12px);
    }}
    .l4-kpi-val {{ font-size: clamp(26px, 3vw, 36px); font-weight: 850; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; color: var(--text); }}
    .l4-kpi-suf {{ color: var(--accent); font-size: 0.72em; margin-left: 2px; }}
    .l4-kpi-lbl {{ font-size: 12.5px; color: var(--muted); font-weight: 600; margin-top: 2px; }}

    /* Asymmetric Bento Grid */
    .bento {{
      display: grid; grid-template-columns: repeat(12, 1fr); gap: 18px; margin-bottom: 42px;
    }}
    .span-7 {{ grid-column: span 7; }}
    .span-5 {{ grid-column: span 5; }}
    .span-4 {{ grid-column: span 4; }}
    .bento h3 {{ margin: 14px 0 8px; font-size: 19px; font-weight: 800; letter-spacing: -0.02em; }}
    .bento p {{ margin: 0; font-size: 14px; color: var(--muted); }}
    .icon-chip {{
      width: 40px; height: 40px; border-radius: 12px; display: inline-flex; align-items: center; justify-content: center;
      background: var(--surface2); border: 1px solid var(--border); color: var(--accent);
    }}

    /* Interactive Showcase Tabs */
    .tab-bar {{
      display: inline-flex; gap: 6px; padding: 5px; border-radius: 999px;
      background: var(--surface2); border: 1px solid var(--border); margin-bottom: 18px; flex-wrap: wrap;
    }}
    .tab-btn {{
      border: none; background: transparent; color: var(--muted); font-weight: 700; font-size: 13px;
      padding: 8px 16px; border-radius: 999px; cursor: pointer; transition: background .2s, color .2s;
    }}
    .tab-btn.active {{ background: var(--grad); color: var(--btn-txt); }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; animation: fadeIn .35s ease; }}
    .tab-pill {{
      display: inline-block; margin-top: 12px; padding: 5px 12px; border-radius: 999px;
      font-size: 12px; font-weight: 700; color: var(--accent); background: var(--surface2); border: 1px solid var(--border);
    }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}

    /* Scroll Blur-to-Sharp Reveal */
    .reveal {{
      opacity: 0; filter: blur(8px); transform: translateY(22px);
      transition: opacity .65s cubic-bezier(0.22, 1, 0.36, 1), filter .65s ease, transform .65s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .reveal.in {{ opacity: 1; filter: blur(0); transform: translateY(0); }}

    /* Multi-column Footer */
    footer {{
      margin-top: 48px; padding-top: 28px; border-top: 1px solid var(--border);
      display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 24px; font-size: 13px; color: var(--muted);
    }}
    footer h4 {{ color: var(--text); font-size: 13px; margin: 0 0 10px; font-weight: 700; }}
    footer a {{ display: block; color: var(--muted); text-decoration: none; margin-bottom: 6px; }}
    footer a:hover {{ color: var(--accent); }}

    @media (max-width: 960px) {{
      .hero {{ grid-template-columns: 1fr; padding-top: 40px; }}
      .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
      .span-7, .span-5, .span-4 {{ grid-column: span 12; }}
      footer {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 680px) {{
      .nav-links, .nav-cta {{ display: none; }}
      .menu-btn {{ display: inline-flex; }}
      .page {{ padding: 14px 16px 48px; }}
      .kpi-grid {{ grid-template-columns: repeat(2, 1fr); gap: 10px; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .orb, .pulse-dot {{ animation: none !important; }}
      .reveal {{ opacity: 1 !important; filter: none !important; transform: none !important; transition: none !important; }}
      .tilt-card {{ transform: none !important; }}
    }}
  </style>
</head>
<body>
  <div class="aurora-bg" aria-hidden="true">
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>
    <div class="orb orb-3"></div>
  </div>

  <div class="page">
    <header class="pill-nav">
      <a class="brand" href="#">
        <svg width="26" height="26" viewBox="0 0 28 28" fill="none" aria-hidden="true">
          <rect x="2" y="2" width="24" height="24" rx="8" stroke="currentColor" stroke-opacity="0.25" stroke-width="1.5"/>
          <path d="M8 18L14 7L20 18H8Z" fill="{accent}" fill-opacity="0.9"/>
          <circle cx="14" cy="14" r="2.2" fill="{bg}"/>
        </svg>
        <span>{brand}</span>
      </a>
      <nav class="nav-links" aria-label="Primary">{nav_html}</nav>
      <a class="btn-shimmer nav-cta" href="#action" style="padding:9px 18px;font-size:13px;">{cta_primary}</a>
      <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false">Menu ▾</button>
    </header>
    <div class="mobile-drawer" id="mobileDrawer">{nav_html}<a href="#action">{cta_primary}</a></div>

    <section class="hero" id="overview">
      <div class="reveal in">
        <span class="l4-badge"><span class="pulse-dot"></span>{eyebrow}</span>
        <h1>{headline}</h1>
        <p class="hero-sub">{sub}</p>
        <div class="hero-actions">
          <a class="btn-shimmer" href="#action">{cta_primary} →</a>
          <a class="btn-ghost" href="#showcase">{cta_secondary}</a>
        </div>
      </div>

      <div class="tilt-card reveal in" id="action">
        <h2 class="form-title">{form_title}</h2>
        <p class="form-sub">Accessible inputs, WCAG AAA contrast & live feedback.</p>
        <form id="l4Form">
          <div class="field"><label for="f1">{f1_label}</label><input id="f1" type="text" placeholder="{f1_ph}" required /></div>
          <div class="field"><label for="f2">{f2_label}</label><input id="f2" type="text" placeholder="{f2_ph}" required /></div>
          <div class="field"><label for="f3">{f3_label}</label><input id="f3" type="email" placeholder="{f3_ph}" required /></div>
          <button class="btn-shimmer" type="submit" style="width:100%;margin-top:6px;">{submit_lbl}</button>
          <div class="form-toast" id="formToast">✓ Submitted successfully — preview interaction verified.</div>
        </form>
      </div>
    </section>

    <section class="kpi-grid">{kpi_html}</section>

    <section class="bento" id="showcase">
      <div class="tilt-card span-7 reveal">
        <div class="tab-bar" role="tablist">
          <button class="tab-btn active" type="button" data-tab="t1">{tab1[0]}</button>
          <button class="tab-btn" type="button" data-tab="t2">{tab2[0]}</button>
          <button class="tab-btn" type="button" data-tab="t3">{tab3[0]}</button>
        </div>
        <div class="tab-panel active" id="t1">
          <h3>{tab1[0]}</h3>
          <p>{tab1[1]}</p>
          <span class="tab-pill">● {tab1[2]}</span>
        </div>
        <div class="tab-panel" id="t2">
          <h3>{tab2[0]}</h3>
          <p>{tab2[1]}</p>
          <span class="tab-pill">● {tab2[2]}</span>
        </div>
        <div class="tab-panel" id="t3">
          <h3>{tab3[0]}</h3>
          <p>{tab3[1]}</p>
          <span class="tab-pill">● {tab3[2]}</span>
        </div>
      </div>

      <div class="tilt-card span-5 reveal">
        <div style="display:flex;align-items:center;justify-content:space-between;">
          <span style="font-size:12px;font-weight:800;letter-spacing:0.06em;color:var(--accent);">LIVE UX VELOCITY</span>
          <span style="font-size:12px;color:var(--muted);font-weight:600;">38 → 98</span>
        </div>
        <svg viewBox="0 0 360 140" width="100%" height="140" style="margin-top:10px;display:block;" aria-label="UX score improvement sparkline">
          <defs>
            <linearGradient id="l4Spark" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
              <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
            </linearGradient>
          </defs>
          <line x1="0" y1="30" x2="360" y2="30" stroke="currentColor" stroke-opacity="0.08" stroke-dasharray="4 4"/>
          <line x1="0" y1="75" x2="360" y2="75" stroke="currentColor" stroke-opacity="0.08" stroke-dasharray="4 4"/>
          <line x1="0" y1="120" x2="360" y2="120" stroke="currentColor" stroke-opacity="0.12"/>
          <path d="M8,118 C65,112 95,88 150,74 C210,58 255,34 352,18 L352,126 L8,126 Z" fill="url(#l4Spark)"/>
          <path d="M8,118 C65,112 95,88 150,74 C210,58 255,34 352,18" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
          <circle cx="8" cy="118" r="4.5" fill="{accent}"/>
          <circle cx="150" cy="74" r="4.5" fill="{accent}"/>
          <circle cx="352" cy="18" r="6" fill="{accent}"/>
        </svg>
        <p style="font-size:12.5px;color:var(--muted);margin:8px 0 0;">Inline vector trend generated zero-dependency for instant Retina sharpness.</p>
      </div>
    </section>

    <section class="bento" id="bento">
      <div class="tilt-card span-4 reveal">
        <span class="icon-chip">◈</span>
        <h3>{bento_a[0]}</h3>
        <p>{bento_a[1]}</p>
      </div>
      <div class="tilt-card span-4 reveal">
        <span class="icon-chip">✦</span>
        <h3>{bento_b[0]}</h3>
        <p>{bento_b[1]}</p>
      </div>
      <div class="tilt-card span-4 reveal">
        <span class="icon-chip">◉</span>
        <h3>{bento_c[0]}</h3>
        <p>{bento_c[1]}</p>
      </div>
    </section>

    <footer>
      <div>
        <strong style="color:var(--text);font-size:15px;">{brand}</strong>
        <p style="margin:8px 0 0;max-width:340px;">Generated by ROAST//LAB Level 4 Premium Edition — WCAG AAA contrast, motion choreography, and responsive Bento architecture.</p>
      </div>
      <div>
        <h4>Experience</h4>
        <a href="#overview">Overview</a>
        <a href="#showcase">Interactive Tabs</a>
        <a href="#bento">Capabilities</a>
      </div>
      <div>
        <h4>Standards</h4>
        <a href="#action">WCAG 2.2 AAA</a>
        <a href="#showcase">Reduced Motion</a>
        <a href="#bento">Zero Overflow</a>
      </div>
    </footer>
  </div>

  <script>
    // Mobile drawer toggle
    const menuBtn = document.getElementById('menuBtn');
    const drawer = document.getElementById('mobileDrawer');
    if (menuBtn && drawer) {{
      menuBtn.addEventListener('click', () => {{
        const open = drawer.classList.toggle('open');
        menuBtn.setAttribute('aria-expanded', String(open));
      }});
    }}
    // Interactive tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        const panel = document.getElementById(btn.dataset.tab);
        if (panel) panel.classList.add('active');
      }});
    }});
    // Cursor-tracking spotlight + subtle 3D tilt
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduceMotion) {{
      document.querySelectorAll('.tilt-card').forEach(card => {{
        card.addEventListener('mousemove', e => {{
          const r = card.getBoundingClientRect();
          const x = e.clientX - r.left, y = e.clientY - r.top;
          card.style.setProperty('--mx', x + 'px');
          card.style.setProperty('--my', y + 'px');
          const rx = ((y / r.height) - 0.5) * -4.5;
          const ry = ((x / r.width) - 0.5) * 4.5;
          card.style.transform = `perspective(900px) rotateX(${{rx}}deg) rotateY(${{ry}}deg)`;
        }});
        card.addEventListener('mouseleave', () => {{ card.style.transform = ''; }});
      }});
    }}
    // Scroll-triggered blur-to-sharp reveals
    const io = new IntersectionObserver(entries => {{
      entries.forEach(en => {{ if (en.isIntersecting) en.target.classList.add('in'); }});
    }}, {{ threshold: 0.12 }});
    document.querySelectorAll('.reveal').forEach(el => io.observe(el));
    // KPI Count-Up
    document.querySelectorAll('.count-up').forEach(el => {{
      const target = parseFloat(el.dataset.target || '0');
      const isDec = String(el.dataset.target || '').includes('.');
      if (reduceMotion || isNaN(target)) return;
      const start = performance.now(), dur = 1100;
      const tick = now => {{
        const p = Math.min((now - start) / dur, 1);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = isDec ? (target * eased).toFixed(1) : Math.round(target * eased).toString();
        if (p < 1) requestAnimationFrame(tick);
      }};
      requestAnimationFrame(tick);
    }});
    // Demo form feedback
    const form = document.getElementById('l4Form');
    const toast = document.getElementById('formToast');
    if (form && toast) {{
      form.addEventListener('submit', e => {{
        e.preventDefault();
        toast.classList.add('show');
      }});
    }}
  </script>
</body>
</html>"""


def _build_level_mock_redesign(html_code: Optional[str], palette: dict, level: str) -> Optional[str]:
    """Produce dramatically distinct mock outputs for Level 1 (polish), Level 2 (balanced),
    and Level 4 (premium). Level 3 (complete) returns None to use the full L3 generators."""
    if level == "premium":
        return _build_premium_mock_redesign(html_code, palette)
    if not html_code or level == "complete":
        return None

    is_light = bool(palette.get("is_light"))
    bg = palette["bg"]
    card_bg = palette["card_bg"]
    card_border = palette["card_border"]
    text = "#0f172a" if is_light else "#f8fafc"
    muted = "#475569" if is_light else "#94a3b8"
    accent = palette["primary_color"]
    btn_grad = palette["accent_gradient"]
    btn_txt = palette.get("btn_text_color", "#ffffff")
    input_bg = "#ffffff" if is_light else "rgba(15, 23, 42, 0.75)"
    border_subtle = "rgba(15, 23, 42, 0.14)" if is_light else "rgba(255, 255, 255, 0.12)"

    body_match = re.search(r"<body[^>]*>([\s\S]*?)</body>", html_code, flags=re.IGNORECASE)
    raw_body = body_match.group(1) if body_match else html_code
    lower = html_code.lower()

    # -------------------------------------------------------------------------
    # LEVEL 1: COLOR & UI ONLY — Keeps the EXACT original layout & exact words!
    # -------------------------------------------------------------------------
    if level == "polish":
        return f"""<!DOCTYPE html>
<html lang="en" data-bs-theme="{'light' if is_light else 'dark'}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Level 1 · Color & UI Polish</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      background: {bg};
      color: {text};
      font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
      padding: 28px 20px;
    }}
    .l1-note {{
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: {accent};
      border: 1px solid {accent};
      padding: 4px 10px;
      border-radius: 4px;
      margin-bottom: 18px;
    }}
    .box, .hero, .nav, .content, .col {{
      background: {card_bg} !important;
      color: {text} !important;
      border: 1px solid {border_subtle} !important;
      border-radius: 8px;
      padding: 18px 20px;
      max-width: 520px;
      margin-bottom: 14px;
      float: none !important;
      width: auto !important;
      white-space: normal !important;
    }}
    h1, h2, h3 {{
      color: {text} !important;
      text-decoration: none !important;
      font-size: 20px !important;
      margin: 8px 0 10px !important;
    }}
    label {{
      color: {text} !important;
      font-size: 13px !important;
      font-weight: 600 !important;
      display: inline-block;
      min-width: 100px;
    }}
    p, font {{
      color: {muted} !important;
      font-size: 13px !important;
    }}
    input[type="text"], input[type="email"], input[type="password"] {{
      width: 240px !important;
      max-width: 100%;
      padding: 7px 10px !important;
      margin: 4px 0 !important;
      border-radius: 6px;
      border: 1px solid {border_subtle} !important;
      background: {input_bg} !important;
      color: {text} !important;
    }}
    button, .btn {{
      background: {btn_grad} !important;
      color: {btn_txt} !important;
      border: none !important;
      border-radius: 6px;
      padding: 9px 16px !important;
      font-size: 13px !important;
      font-weight: 700 !important;
      cursor: pointer;
    }}
    a {{ color: {accent} !important; margin-right: 14px; font-size: 13px; text-decoration: none; }}
    marquee {{
      background: rgba(148, 163, 184, 0.12);
      color: {accent} !important;
      padding: 6px 10px;
      border-radius: 4px;
      font-size: 12px;
      font-weight: 700;
      margin-bottom: 10px;
    }}
  </style>
</head>
<body>
  <div class="l1-note">L1 · Color &amp; UI Only — Same Layout, Same Copy</div>
  {raw_body}
</body>
</html>"""

    # -------------------------------------------------------------------------
    # LEVEL 2: UI + CONTENT REFRESH — Modernized cards, 2-col grid, fresh copy!
    # -------------------------------------------------------------------------
    is_landing = any(k in lower for k in ["clearpay", "landing", "settlements", "cloud", "hero"])
    is_nav = "nav" in lower and ("carepulse" in lower or "appointments" in lower or "products" in lower)

    if is_landing:
        inner_html = f"""
        <div class="row g-4 align-items-center">
          <div class="col-12 col-md-7">
            <span class="l2-chip">Updated Copy · Level 2</span>
            <h1 class="display-6 fw-bold mt-3 mb-2">Fast, Clear Team Payouts</h1>
            <p class="l2-muted mb-4">Move money across borders in seconds with upfront fees, real-time tracking, and cleaner audit-ready statements.</p>
            <div class="d-flex flex-wrap gap-2">
              <button class="btn-l2">Get Started Free</button>
              <button class="btn-l2-ghost">See Live Rates</button>
            </div>
          </div>
          <div class="col-12 col-md-5">
            <div class="l2-stat-box">
              <div class="l2-stat">99.9%</div>
              <div class="l2-muted small">Settlement uptime across 40+ currencies</div>
              <hr style="border-color:{border_subtle}" />
              <div class="l2-stat">0.4s</div>
              <div class="l2-muted small">Average payout confirmation time</div>
            </div>
          </div>
        </div>"""
    elif is_nav:
        inner_html = f"""
        <div class="d-flex flex-wrap align-items-center justify-content-between gap-3 pb-3 mb-4" style="border-bottom:1px solid {border_subtle}">
          <strong class="fs-5" style="color:{text}">CarePulse <span style="color:{accent}">Health</span></strong>
          <div class="d-flex flex-wrap gap-3 small">
            <a href="#" style="color:{text};text-decoration:none">Appointments</a>
            <a href="#" style="color:{muted};text-decoration:none">Lab Reports</a>
            <a href="#" style="color:{muted};text-decoration:none">Prescriptions</a>
            <a href="#" style="color:{muted};text-decoration:none">Support</a>
          </div>
          <button class="btn-l2" style="padding:7px 16px;font-size:12px">Book Visit</button>
        </div>
        <div class="row g-3">
          <div class="col-12 col-md-6"><div class="l2-stat-box"><h5 class="fw-bold mb-1">Next Appointment</h5><p class="l2-muted small mb-0">Dr. Sana Malik · Tomorrow at 10:30 AM</p></div></div>
          <div class="col-12 col-md-6"><div class="l2-stat-box"><h5 class="fw-bold mb-1">Latest Lab Result</h5><p class="l2-muted small mb-0">Blood Panel Ready · All values normal</p></div></div>
        </div>"""
    else:
        inner_html = f"""
        <div class="d-flex align-items-center justify-content-between mb-3">
          <div>
            <span class="l2-chip">Fall Term · Open Now</span>
            <h2 class="fw-bold mt-2 mb-1">Course Enrollment</h2>
            <p class="l2-muted small mb-0">Reserve your classes in under 60 seconds.</p>
          </div>
        </div>
        <form class="row g-3">
          <div class="col-12 col-sm-6">
            <label class="form-label small fw-semibold">Full Name</label>
            <input class="l2-input" type="text" placeholder="e.g. Ayesha Khan" />
          </div>
          <div class="col-12 col-sm-6">
            <label class="form-label small fw-semibold">Student Roll No</label>
            <input class="l2-input" type="text" placeholder="F2025CS013" />
          </div>
          <div class="col-12">
            <label class="form-label small fw-semibold">University Email</label>
            <input class="l2-input" type="email" placeholder="name@university.edu" />
          </div>
          <div class="col-12">
            <label class="form-label small fw-semibold">Portal Password</label>
            <input class="l2-input" type="password" placeholder="Create a secure PIN" />
          </div>
          <div class="col-12 d-flex flex-wrap align-items-center justify-content-between gap-2 pt-2">
            <label class="small l2-muted mb-0"><input type="checkbox" checked class="me-2" />Send me deadline reminders</label>
            <button type="button" class="btn-l2">Complete Enrollment →</button>
          </div>
        </form>"""

    return f"""<!DOCTYPE html>
<html lang="en" data-bs-theme="{'light' if is_light else 'dark'}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Level 2 · UI + Content Refresh</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" />
  <style>
    body {{
      margin: 0;
      min-height: 100vh;
      background: {bg};
      color: {text};
      font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 28px 16px;
    }}
    .l2-card {{
      width: 100%;
      max-width: 720px;
      background: {card_bg};
      border: {card_border};
      border-radius: 18px;
      padding: 32px;
      box-shadow: 0 22px 50px rgba(0, 0, 0, 0.28);
    }}
    .l2-chip {{
      display: inline-block;
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      background: rgba(148, 163, 184, 0.14);
      color: {accent};
      border: 1px solid {accent};
    }}
    .l2-muted {{ color: {muted}; }}
    .l2-input {{
      width: 100%;
      padding: 10px 14px;
      border-radius: 10px;
      background: {input_bg};
      border: 1px solid {border_subtle};
      color: {text};
    }}
    .l2-stat-box {{
      padding: 20px;
      border-radius: 14px;
      border: 1px solid {border_subtle};
      background: rgba(148, 163, 184, 0.08);
    }}
    .l2-stat {{ font-size: 30px; font-weight: 800; color: {accent}; line-height: 1.1; }}
    .btn-l2 {{
      background: {btn_grad};
      color: {btn_txt};
      border: none;
      border-radius: 10px;
      padding: 11px 22px;
      font-weight: 700;
      cursor: pointer;
    }}
    .btn-l2-ghost {{
      background: transparent;
      color: {text};
      border: 1px solid {border_subtle};
      border-radius: 10px;
      padding: 11px 20px;
      font-weight: 600;
      cursor: pointer;
    }}
  </style>
</head>
<body>
  <div class="l2-card">
    {inner_html}
  </div>
</body>
</html>"""


def analyze_ui(
    html_code: Optional[str] = None,
    image_bytes: Optional[bytes] = None,
    mime_type: Optional[str] = None,
    tone: str = "constructive",
    theme: str = "midnight_slate",
    improvement_level: str = "complete"
) -> UIAuditResponse:
    use_mock = os.getenv("MOCK_AI", "true").lower() == "true"
    api_key = os.getenv("GEMINI_API_KEY", "")
    level = (improvement_level or "complete").strip().lower()
    if level not in {"polish", "balanced", "complete", "premium"}:
        level = "complete"

    if use_mock or not api_key or api_key == "your_api_key_here":
        time.sleep(0.5)
        res = get_mock_audit(tone, html_code, theme)
        level_html = _build_level_mock_redesign(html_code, get_theme_palette(theme), level)
        if level_html:
            res.redesigned_html = enforce_theme_contrast(level_html, get_theme_palette(theme))
        return res

    try:
        from google.genai import types

        palette = get_theme_palette(theme)

        tone_instruction = (
            "Deliver a RUTHLESS, razor-sharp, deadpan-savage roast strictly mocking the UI/UX design mistakes "
            "(never target race, gender, religion, or any protected group). Write like a sleep-deprived Principal Designer "
            "who just lost all hope in humanity looking at this HTML. Use biting dark-dry humor, brutal metaphors "
            "(e.g., 'crime scene in 1080p', 'looks like a ransom note rendered in IE6', 'retinas just filed a restraining order', "
            "'accessibility lawsuit speedrun', 'visual equivalent of stepping on a Lego in the dark', 'this contrast ratio is a war crime', "
            "'even your CSS is begging to be deleted'), plus sharp internet slang ('who let bro cook', 'caught in 4K', 'emotional damage'). "
            "Make EVERY roast specific to the exact element/CSS property you are critiquing, while still keeping the 'fix' field accurate, technical, and immediately usable."
            if tone.lower() == "brutal" else
            "Provide a strictly professional, straight-upfront, no-joke Principal UX & WCAG Engineering critique. "
            "Do NOT use humor, sarcasm, memes, or casual slang—state the exact technical flaw and measurable UX impact directly."
        )

        code_context = ""
        if html_code:
            numbered_lines = "\n".join(f"{i+1}: {line}" for i, line in enumerate(html_code.splitlines()))
            static_res = analyze_html_static(html_code)
            static_summary = static_res.get("prompt_summary", "")
            code_context = f"""
When HTML/CSS source code is provided below, analyze each line carefully.
For each critique where applicable:
1. Specify 'line_number': The exact line number in the source code where the offending element, CSS property, or HTML tag resides.
2. Specify 'code_snippet': A concise snippet of the offending tag or CSS rule (e.g., '<font color="red">', 'width: 1400px;', etc.).
If an image is analyzed without code, line_number and code_snippet may be null.

{static_summary}

Source code with line numbers:
{numbered_lines}
"""

        if level == "polish":
            level_instruction = """
IMPROVEMENT LEVEL 1 — STRICT COLOR & UI POLISH ONLY (DO NOT REDESIGN LAYOUT OR COPY):
- ABSOLUTELY FORBIDDEN: changing ANY word, heading, label, or button text. Copy MUST stay 100% verbatim!
- ABSOLUTELY FORBIDDEN: adding new sections, navbars, footers, badges, icons, stats, subtitles, placeholders, or 2-column grids.
- Keep the EXACT SAME HTML structure and single-column element order as the original input.
- ONLY replace the CSS inside <style> to fix color contrast (WCAG AAA), switch to a clean system font, improve spacing/padding/borders, and soften corners.
- Include a tiny unobtrusive top-left pill saying: "L1 · Style & Color Only".
"""
        elif level == "balanced":
            level_instruction = """
IMPROVEMENT LEVEL 2 — UI CARD + SOME CONTENT REFRESH (MODERATE UPGRADE):
- Upgrade the layout into ONE clean, centered Bootstrap 5 card (max-width: 640px) — do NOT add a full navbar, hero banner, stats grid, sidebar, or footer.
- Replace deprecated tags like <marquee> and <font> with modern clean equivalents.
- IMPROVE ~50% of the copy: sharpen the heading, add ONE short helper subtitle, rewrite awkward labels/checkbox text, add realistic placeholders, and make the CTA button text clear and modern.
- Group paired fields into a clean 2-column Bootstrap row (`col-12 col-sm-6`).
- Include a subtle pill at the top of the card saying: "L2 · UI + Content Refresh".
"""
        elif level == "complete":
            level_instruction = """
IMPROVEMENT LEVEL 3 — COMPLETE REBUILD + ANIMATIONS & GRAPHICS (DRAMATIC FULL-PAGE SHOWPIECE):
- Make this look like a $50,000 modern SaaS web application — NIGHT-AND-DAY different from L1 and L2!
- MUST include ALL of these architectural sections:
  1. A sleek **top navigation bar** with brand logo SVG, 3-4 links, and a CTA button.
  2. A **split-screen / multi-column desktop layout** (left marketing/info column with headline, value-prop bullets, and 2-3 metric/trust cards; right glassmorphic interactive card/form/dashboard).
  3. **Completely rewritten modern product copy** (compelling headline, benefit descriptions, micro-copy, modern CTAs).
  4. **REAL CSS ANIMATIONS (`@keyframes`)**:
     - Smooth staggered entrance animations (`fadeUp` / `slideIn`) on hero text, cards, and form fields.
     - An **animated floating ambient glow orb** or shifting gradient mesh in the background (`@keyframes floatOrb` / `gradientShift`).
     - Tactile **hover lift & light-shimmer sweep** transitions on buttons and cards.
     - A subtle pulsing status dot next to the badge (`@keyframes pulse`).
  5. **CUSTOM GRAPHICS & VISUALS**:
     - Include at least 2 crisp **inline SVG graphics** (e.g., an abstract geometric hero/background illustration, brand logo mark, glowing wave divider, or clean UI feature icons).
     - Layered radial gradients, subtle glassmorphism, crisp accent badges, and a clean minimal **footer**.
- Respect `prefers-reduced-motion: reduce`.
- Include a crisp pulsing badge saying: "L3 · Rebuild + Motion".
"""
        else:
            level_instruction = """
IMPROVEMENT LEVEL 4 — PREMIUM FLAGSHIP EXPERIENCE (DRAMATICALLY BEYOND LEVEL 3 — AWWWARDS / APPLE KEYNOTE LEVEL):
- CRITICAL: Do NOT return a plain 2-column Level 3 SaaS layout! Level 4 MUST look like a different league of product entirely — unmistakably richer, deeper, and more interactive than Level 3.
- MUST include ALL of the following flagship elements in one standalone HTML5 document:
  1. **Floating frosted-glass pill navbar** (`border-radius: 999px`, `backdrop-filter: blur(18px)`) with bespoke inline SVG brand emblem, links, shimmer CTA, and a working mobile drawer toggle.
  2. **Multi-layer animated aurora mesh background + subtle architectural grid** (3 drifting radial glow orbs with `@keyframes`).
  3. **Editorial Hero + Glass Action Card + Animated Count-Up KPI Strip** (`data-target` vanilla JS count-up, `tabular-nums`).
  4. **Asymmetric 12-column Bento Grid** featuring:
     - An **interactive clickable Tabbed Showcase** (3 working tabs in vanilla `<script>` switching rich content panels with fade animations).
     - A **bespoke multi-element inline SVG sparkline / velocity chart** with gradient fill & data points.
     - 3 spotlight feature Bento cards with **mouse-tracking radial glow (`--mx`/`--my`) AND subtle 3D perspective tilt** on hover.
  5. **Scroll-choreographed blur-to-sharp reveals** (`IntersectionObserver` transitioning `opacity: 0; filter: blur(8px); transform: translateY(22px)` → crisp visible state).
  6. **Signature shimmer sweep CTAs** (`::after` diagonal light sweep on hover + `:active` scale press).
  7. **Multi-column flagship footer** with brand summary, Experience links, and Standards links.
- Respect `prefers-reduced-motion: reduce`.
- Include a glowing pulsing pill badge saying: "L4 · PREMIUM EDITION".
"""

        system_instruction = f"""
You are a Principal UI/UX Architect and Web Technologies Expert.
Evaluate the provided user interface (which may be provided as raw HTML/CSS code or as a visual UI screenshot).

{level_instruction}

Perform a thorough design audit:
1. Provide an overall score (0 to 100).
2. Provide individual scores (0 to 100) for Contrast, Visual Hierarchy, Spacing, and Responsiveness.
3. List 3 to 5 critical and high-impact design critiques. Each critique must specify:
   - category: One of 'Contrast', 'Hierarchy', 'Spacing', or 'Responsiveness'
   - severity: 'Critical', 'Moderate', or 'Polish'
   - line_number: The line number in the source code where the flaw appears (if source code provided), otherwise null.
   - code_snippet: The exact offending HTML or CSS code snippet, otherwise null.
   - roast: {tone_instruction}
   - fix: Practical, concrete Bootstrap 5 classes or CSS rules to fix it.
4. Produce a redesigned_html: A complete, fully standalone, beautiful, responsive HTML5 document styled with Bootstrap 5 CDN.
   CRITICAL CONTRAST & ACCESSIBILITY REQUIREMENTS:
   - Requested Color Theme: '{palette['name']}'.
   - Theme Background: {palette['bg']}, Card: {palette['card_bg']}, Accent Gradient: {palette['accent_gradient']}.
   - Primary Accent & Highlight Color: {palette['primary_color']}.
   - HTML ROOT ATTRIBUTE: Always set `<html lang="en" data-bs-theme="{'light' if palette.get('is_light') else 'dark'}">`.
   - MAXIMUM READABILITY RULE: All text must pass WCAG AAA (contrast ratio >= 7:1 against its background).
   - {"LIGHT THEME TEXT RULE: This is a LIGHT theme. Headings MUST be dark (" + palette['text_color'] + " / #0f172a) and body text MUST be dark slate (#334155). NEVER use white text on light cards or light backgrounds." if palette.get("is_light") else "DARK THEME TEXT RULE: Headings must be crisp white (#ffffff), body text must be clean light (#f1f5f9 or #e2e8f0), and muted captions must be #cbd5e1. NEVER use text-dark, text-black, #000, #212529, or dark blue/purple text on dark backgrounds."}
   - Button text on primary gradient buttons must use {palette.get('btn_text_color', '#ffffff')} for crisp contrast.
   - Any badges, icons, highlights, or links MUST use high-contrast {palette['primary_color']}.
   CRITICAL RESPONSIVE DESIGN REQUIREMENTS (DESKTOP / TABLET / MOBILE):
   - Always include `<meta name="viewport" content="width=device-width, initial-scale=1.0">` and `overflow-x: hidden`.
   - Use true mobile-first Bootstrap 5 breakpoints so the layout visibly reflows across Desktop (1200px+), Tablet (768px), and Mobile (390px): e.g. `col-12 col-sm-6` for form pairs, `col-12 col-md-6 col-lg-4` for cards, `d-grid d-sm-flex` for CTA button groups, and `navbar-expand-lg` with a working Bootstrap toggler for navbars.
   - Use fluid `clamp()` typography, touch-friendly `16px` inputs on mobile, and `@media (max-width: 768px)` / `@media (max-width: 480px)` rules so there is zero horizontal clipping or overflow at 768px or 390px.

{code_context}

Strictly adhere to the output JSON schema.
"""

        contents = []
        if html_code:
            contents.append(f"Here is the raw HTML/CSS to audit:\n```html\n{html_code}\n```")
        
        if image_bytes and mime_type:
            contents.append(
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_type
                )
            )

        result, model_name = _call_gemini_json(
            api_key,
            contents,
            system_instruction,
            UIAuditResponse,
            temperature=0.82 if level == "premium" else 0.7,
            prefer_strongest=(level == "premium"),
        )
        if level == "premium":
            if _is_l4_weak(result.redesigned_html):
                print("Live L4 output was too close to L3; upgrading to flagship L4 architecture.")
                result.redesigned_html = _build_premium_mock_redesign(html_code, palette)
            else:
                result.redesigned_html = _enforce_level4_flagship_polish(result.redesigned_html, palette)
        result.redesigned_html = enforce_theme_contrast(result.redesigned_html, palette)
        result.is_mock = False
        result.model_used = model_name
        return result

    except Exception as e:
        print(f"Live Gemini API call failed: {e}. Falling back to mock audit.")
        res = get_mock_audit(tone, html_code, theme)
        level_html = _build_level_mock_redesign(html_code, get_theme_palette(theme), level)
        if level_html:
            res.redesigned_html = enforce_theme_contrast(level_html, get_theme_palette(theme))
        return res


def _clean_schema_dict(d):
    if isinstance(d, dict):
        d.pop("additionalProperties", None)
        for v in list(d.values()):
            _clean_schema_dict(v)
    elif isinstance(d, list):
        for item in d:
            _clean_schema_dict(item)


def _get_genai_client(api_key: str):
    from google import genai
    if api_key not in _CLIENT_CACHE:
        _CLIENT_CACHE[api_key] = genai.Client(api_key=api_key)
    return _CLIENT_CACHE[api_key]


def _is_l4_weak(html: str) -> bool:
    """Detect if a live LLM took shortcuts on Level 4 and returned a plain L3-like page."""
    if not html or len(html) < 6000:
        return True
    low = html.lower()
    checks = [
        "<nav" in low,
        "<svg" in low,
        "<script" in low,
        "bento" in low or "tab-btn" in low or "role=\"tablist\"" in low or "tablist" in low,
        "keyframes" in low,
        "grid" in low,
    ]
    return sum(checks) < 4


def _enforce_level4_flagship_polish(html: str, palette: dict) -> str:
    """Deterministically layer flagship Level 4 motion, aurora mesh, 3D tilt,
    spotlight glow, shimmer CTAs, scroll progress bar, and L4 badge onto ANY
    live Gemini Level 4 output so it is ALWAYS leagues above Level 3."""
    if not html:
        return html
    if "l4-flagship-fx" in html:
        return html

    is_light = bool(palette.get("is_light"))
    accent = palette["primary_color"]
    grad = palette["accent_gradient"]
    btn_txt = palette.get("btn_text_color", "#ffffff")
    grid_line = "rgba(15, 23, 42, 0.045)" if is_light else "rgba(255, 255, 255, 0.04)"
    orb_op = "0.20" if is_light else "0.28"

    fx_style = f"""<style id="l4-flagship-fx">
  #l4-scroll-bar {{
    position: fixed; top: 0; left: 0; height: 3px; width: 0%; z-index: 9999;
    background: {grad}; box-shadow: 0 0 12px {accent}; transition: width .1s linear;
  }}
  #l4-aurora-fx {{
    position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;
    background-image: linear-gradient(to right, {grid_line} 1px, transparent 1px),
                      linear-gradient(to bottom, {grid_line} 1px, transparent 1px);
    background-size: 52px 52px;
  }}
  #l4-aurora-fx .l4-orb {{
    position: absolute; border-radius: 999px; filter: blur(95px); opacity: {orb_op};
    animation: l4Drift 18s ease-in-out infinite alternate;
  }}
  #l4-aurora-fx .l4-o1 {{ width: 520px; height: 520px; top: -160px; left: -120px; background: {accent}; }}
  #l4-aurora-fx .l4-o2 {{ width: 460px; height: 460px; bottom: -160px; right: -120px; background: #6366f1; animation-delay: -6s; }}
  #l4-aurora-fx .l4-o3 {{ width: 320px; height: 320px; top: 38%; left: 48%; background: #ec4899; opacity: 0.16; animation-delay: -11s; }}
  @keyframes l4Drift {{
    0% {{ transform: translate3d(0,0,0) scale(1); }}
    100% {{ transform: translate3d(44px,-32px,0) scale(1.14); }}
  }}
  body > *:not(#l4-aurora-fx):not(#l4-scroll-bar):not(script):not(style) {{ position: relative; z-index: 1; }}
  #l4-floating-badge {{
    position: fixed; right: 16px; bottom: 16px; z-index: 9990;
    display: inline-flex; align-items: center; gap: 8px;
    padding: 7px 14px; border-radius: 999px; font: 800 10.5px/1 system-ui, sans-serif;
    letter-spacing: 0.08em; color: {accent};
    background: {'rgba(255,255,255,0.88)' if is_light else 'rgba(10,14,26,0.86)'};
    border: 1px solid {accent}; backdrop-filter: blur(14px);
    box-shadow: 0 12px 30px -10px {accent};
  }}
  #l4-floating-badge .l4-dot {{
    width: 7px; height: 7px; border-radius: 999px; background: {accent};
    box-shadow: 0 0 0 0 {accent}; animation: l4Pulse 2s infinite;
  }}
  @keyframes l4Pulse {{
    0% {{ box-shadow: 0 0 0 0 {accent}; }}
    70% {{ box-shadow: 0 0 0 9px transparent; }}
    100% {{ box-shadow: 0 0 0 0 transparent; }}
  }}
  .l4-tilt-enhanced {{
    position: relative; overflow: hidden;
    transition: transform .16s ease-out, box-shadow .22s ease, border-color .22s ease !important;
    transform-style: preserve-3d;
  }}
  .l4-tilt-enhanced::after {{
    content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity .25s ease;
    background: radial-gradient(320px circle at var(--l4x, 50%) var(--l4y, 50%), color-mix(in srgb, {accent} 24%, transparent), transparent 62%);
  }}
  .l4-tilt-enhanced:hover::after {{ opacity: 1; }}
  .btn-primary, button[type="submit"], .btn-shimmer {{
    position: relative; overflow: hidden;
  }}
  .btn-primary::after, button[type="submit"]::after, .btn-shimmer::after {{
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(110deg, transparent 25%, rgba(255,255,255,0.4) 50%, transparent 75%);
    transform: translateX(-125%); transition: transform .65s ease;
  }}
  .btn-primary:hover::after, button[type="submit"]:hover::after, .btn-shimmer:hover::after {{
    transform: translateX(125%);
  }}
  .btn-primary:active, button[type="submit"]:active {{ transform: scale(0.97); }}
  .l4-reveal {{
    opacity: 0; filter: blur(6px); transform: translateY(18px);
    transition: opacity .6s cubic-bezier(.22,1,.36,1), filter .6s ease, transform .6s cubic-bezier(.22,1,.36,1);
  }}
  .l4-reveal.l4-in {{ opacity: 1; filter: blur(0); transform: translateY(0); }}
  @media (prefers-reduced-motion: reduce) {{
    #l4-aurora-fx .l4-orb, #l4-floating-badge .l4-dot {{ animation: none !important; }}
    .l4-reveal {{ opacity: 1 !important; filter: none !important; transform: none !important; transition: none !important; }}
    .l4-tilt-enhanced {{ transform: none !important; }}
  }}
</style>"""

    fx_body_open = """<div id="l4-scroll-bar" aria-hidden="true"></div>
<div id="l4-aurora-fx" aria-hidden="true"><div class="l4-orb l4-o1"></div><div class="l4-orb l4-o2"></div><div class="l4-orb l4-o3"></div></div>"""

    fx_badge = "" if "L4 · PREMIUM EDITION" in html else (
        '<div id="l4-floating-badge"><span class="l4-dot"></span>L4 · PREMIUM EDITION</div>'
    )

    fx_script = """<script id="l4-flagship-js">
(function(){
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const bar = document.getElementById('l4-scroll-bar');
  if (bar) {
    const onScroll = () => {
      const h = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = h > 0 ? Math.min(100, (window.scrollY / h) * 100) + '%' : '100%';
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
  const cards = document.querySelectorAll('.card, .tilt-card, .bento-card, [class*="shadow-"], article');
  if (!reduce) {
    cards.forEach(c => {
      if (c.offsetHeight < 40 || c.tagName === 'BODY' || c.tagName === 'MAIN') return;
      c.classList.add('l4-tilt-enhanced');
      c.addEventListener('mousemove', e => {
        const r = c.getBoundingClientRect();
        const x = e.clientX - r.left, y = e.clientY - r.top;
        c.style.setProperty('--l4x', x + 'px');
        c.style.setProperty('--l4y', y + 'px');
        const rx = ((y / r.height) - 0.5) * -3.5;
        const ry = ((x / r.width) - 0.5) * 3.5;
        c.style.transform = 'perspective(900px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg)';
      });
      c.addEventListener('mouseleave', () => { c.style.transform = ''; });
    });
  }
  const reveals = document.querySelectorAll('section, footer, .card, .bento-card');
  if (!reduce && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => {
      es.forEach(en => { if (en.isIntersecting) en.target.classList.add('l4-in'); });
    }, { threshold: 0.08 });
    reveals.forEach((el, i) => {
      if (i < 2) return;
      el.classList.add('l4-reveal');
      io.observe(el);
    });
  }
})();
</script>"""

    out = html
    if re.search(r"</head>", out, flags=re.IGNORECASE):
        out = re.sub(r"</head>", fx_style + "\n</head>", out, count=1, flags=re.IGNORECASE)
    else:
        out = fx_style + out

    if re.search(r"<body[^>]*>", out, flags=re.IGNORECASE):
        out = re.sub(r"(<body[^>]*>)", r"\1\n" + fx_body_open, out, count=1, flags=re.IGNORECASE)
    else:
        out = fx_body_open + out

    if re.search(r"</body>", out, flags=re.IGNORECASE):
        out = re.sub(r"</body>", fx_badge + "\n" + fx_script + "\n</body>", out, count=1, flags=re.IGNORECASE)
    else:
        out = out + fx_badge + fx_script

    return out


def _get_model_candidates(fast: bool = False, prefer_strongest: bool = False) -> list[str]:
    if prefer_strongest:
        env_prem = os.getenv("GEMINI_MODELS_PREMIUM", "").strip()
        if env_prem:
            prem_models = [m.strip() for m in env_prem.split(",") if m.strip()]
            if prem_models:
                return prem_models
    if fast:
        env_fast = os.getenv("GEMINI_MODELS_FAST", "").strip()
        if env_fast:
            fast_models = [m.strip() for m in env_fast.split(",") if m.strip()]
            if fast_models:
                return fast_models
    env_models = os.getenv("GEMINI_MODELS", "").strip()
    if env_models:
        models = [m.strip() for m in env_models.split(",") if m.strip()]
    else:
        models = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash"]
    if prefer_strongest and len(models) > 1:
        def _rank(m: str) -> int:
            ml = m.lower()
            if "neon" in ml or "pro" in ml or "carbon" in ml:
                return 0
            if "lite" not in ml:
                return 1
            return 2
        models = sorted(models, key=_rank)
    return models


def get_ai_runtime_info() -> dict:
    """Return non-secret AI runtime metadata for /api/health diagnostics."""
    use_mock = os.getenv("MOCK_AI", "true").lower() == "true"
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    has_key = bool(api_key and api_key != "your_api_key_here")
    return {
        "mock_ai": bool(use_mock or not has_key),
        "has_api_key": has_key,
        "configured_models": _get_model_candidates(fast=False),
        "premium_models": _get_model_candidates(prefer_strongest=True),
        "fast_models": _get_model_candidates(fast=True),
    }


def _call_gemini_json(api_key: str, contents, system_instruction: str, schema_cls, temperature: float = 0.7, use_fast_models: bool = False, prefer_strongest: bool = False):
    from google.genai import types

    client = _get_genai_client(api_key)
    raw_schema = schema_cls.model_json_schema()
    _clean_schema_dict(raw_schema)
    if isinstance(raw_schema.get("properties"), dict):
        raw_schema["properties"].pop("is_mock", None)
        raw_schema["properties"].pop("model_used", None)
    if isinstance(raw_schema.get("required"), list):
        raw_schema["required"] = [r for r in raw_schema["required"] if r not in ("is_mock", "model_used")]

    model_candidates = _get_model_candidates(fast=use_fast_models, prefer_strongest=prefer_strongest)
    response = None
    used_model = None

    for model_name in model_candidates:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=raw_schema,
                    temperature=temperature,
                ),
            )
            if response and response.text:
                used_model = model_name
                print(f"Successfully generated output with live AI model: {model_name}")
                break
        except Exception as err:
            print(f"Model {model_name} failed: {err}. Trying fallback...")

    if not response or not response.text:
        raise RuntimeError("All Gemini models failed to generate content.")

    return schema_cls.model_validate_json(response.text), used_model


def _mock_restyle_html(current_html: str, palette: dict) -> RestyleResponse:
    lower_html = current_html.lower()
    if "l4 · premium edition" in lower_html or "l4-badge" in lower_html:
        html = _build_premium_mock_redesign(current_html, palette)
    elif "nexusai" in lower_html or "saas landing" in lower_html or "enterprise cloud" in lower_html:
        html = generate_landing_redesign(palette)
    elif "navbar" in lower_html:
        html = generate_navbar_redesign(palette)
    else:
        html = generate_form_redesign(palette)
    return RestyleResponse(redesigned_html=enforce_theme_contrast(html, palette), is_mock=True, model_used="mock")


def restyle_html(current_html: str, theme: str = "midnight_slate") -> RestyleResponse:
    palette = get_theme_palette(theme)
    use_mock = os.getenv("MOCK_AI", "true").lower() == "true"
    api_key = os.getenv("GEMINI_API_KEY", "")

    if use_mock or not api_key or api_key == "your_api_key_here":
        return _mock_restyle_html(current_html, palette)

    try:
        system_instruction = f"""
You are a Principal UI/UX Architect.
Restyle the provided HTML5 + Bootstrap 5 page to strictly match the '{palette['name']}' color theme while keeping its layout, sections, text content, and interactive elements intact.

Theme palette requirements:
- Page Background: {palette['bg']}
- Card Background: {palette['card_bg']}
- Card Border: {palette['card_border']}
- Primary Text Color: {palette['text_color']}
- Primary Accent & Highlight Color: {palette['primary_color']}
- Accent Button Gradient: {palette['accent_gradient']}
- Button Shadow: {palette['btn_shadow']}
- HTML Root Attribute: Always set `<html lang="en" data-bs-theme="{'light' if palette.get('is_light') else 'dark'}">`.
- All text and badges MUST have high contrast (>= 7:1) against their background. {"This is a LIGHT theme: use dark readable text (" + palette['text_color'] + ") on light backgrounds and never white text on light cards." if palette.get("is_light") else "This is a DARK theme: use crisp white/light text (#ffffff / #f1f5f9 / #cbd5e1) on dark surfaces and NEVER use text-dark, text-black, or dark text on dark backgrounds."}

Return a complete, self-contained HTML5 document matching the JSON schema.
"""
        contents = [f"Restyle this HTML document with the '{palette['name']}' theme:\n```html\n{current_html}\n```"]
        result, model_name = _call_gemini_json(api_key, contents, system_instruction, RestyleResponse, temperature=0.4, use_fast_models=True)
        result.redesigned_html = enforce_theme_contrast(result.redesigned_html, palette)
        result.is_mock = False
        result.model_used = model_name
        return result
    except Exception as e:
        print(f"Live Gemini restyle failed: {e}. Falling back to mock restyle.")
        return _mock_restyle_html(current_html, palette)


def refine_html(current_html: str, instruction: str, theme: str = "midnight_slate") -> RestyleResponse:
    palette = get_theme_palette(theme)
    use_mock = os.getenv("MOCK_AI", "true").lower() == "true"
    api_key = os.getenv("GEMINI_API_KEY", "")

    def _mock_refine() -> RestyleResponse:
        safe_note = escape(instruction.strip())
        banner = (
            f'\n  <div class="container mt-3 mb-2" style="max-width: 720px;">'
            f'<div class="alert border-0 shadow-sm small mb-0" '
            f'style="background: {palette["card_bg"]}; color: {palette["text_color"]}; '
            f'border-left: 4px solid {palette["primary_color"]} !important;">'
            f'<strong style="color: {palette["primary_color"]};">Refinement Applied (Mock):</strong> {safe_note}'
            f'</div></div>\n'
        )
        if re.search(r"</body>", current_html, flags=re.IGNORECASE):
            updated = re.sub(r"</body>", banner + "</body>", current_html, count=1, flags=re.IGNORECASE)
        else:
            updated = current_html + banner
        return RestyleResponse(redesigned_html=enforce_theme_contrast(updated, palette), is_mock=True, model_used="mock")

    if use_mock or not api_key or api_key == "your_api_key_here":
        time.sleep(0.3)
        return _mock_refine()

    try:
        system_instruction = f"""
You are a Principal UI/UX Architect.
Apply the user's requested refinement to the provided HTML5 + Bootstrap 5 document while preserving the '{palette['name']}' color theme, responsiveness, and WCAG AAA contrast (>= 7:1).

Theme palette:
- Page Background: {palette['bg']}
- Card Background: {palette['card_bg']}
- Card Border: {palette['card_border']}
- Primary Text Color: {palette['text_color']}
- Primary Accent: {palette['primary_color']}
- Accent Gradient: {palette['accent_gradient']}

Return the updated complete, self-contained HTML5 document matching the JSON schema.
"""
        contents = [
            f"Refinement instruction: {instruction.strip()}\n\nCurrent HTML:\n```html\n{current_html}\n```"
        ]
        result, model_name = _call_gemini_json(api_key, contents, system_instruction, RestyleResponse, temperature=0.5)
        result.redesigned_html = enforce_theme_contrast(result.redesigned_html, palette)
        result.is_mock = False
        result.model_used = model_name
        return result
    except Exception as e:
        print(f"Live Gemini refine failed: {e}. Falling back to mock refine.")
        return _mock_refine()
