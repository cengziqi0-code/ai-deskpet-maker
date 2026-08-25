"""根据桌宠设定生成一段可直接内嵌的动画 SVG。

不同物种画不同的耳朵/身体，颜色来自 spec 的调色板，
跳动与眨眼动画节奏来自 spec 的 bounce_seconds / blink_seconds。
"""

from __future__ import annotations

from typing import Any
from xml.sax.saxutils import escape


def _ears(species: str, primary: str, accent: str) -> str:
    if species == "cat":
        return (
            f'<polygon points="70,60 95,20 120,70" fill="{primary}"/>'
            f'<polygon points="170,60 145,20 120,70" fill="{primary}"/>'
        )
    if species == "fox":
        return (
            f'<polygon points="72,58 92,14 122,66" fill="{primary}"/>'
            f'<polygon points="168,58 148,14 118,66" fill="{primary}"/>'
            '<polygon points="80,52 94,28 108,58" fill="#ffffff"/>'
            '<polygon points="160,52 146,28 132,58" fill="#ffffff"/>'
        )
    if species == "dog":
        return (
            f'<ellipse cx="72" cy="74" rx="20" ry="34" fill="{accent}"/>'
            f'<ellipse cx="168" cy="74" rx="20" ry="34" fill="{accent}"/>'
        )
    if species == "bunny":
        return (
            f'<rect x="86" y="0" width="20" height="72" rx="10" fill="{primary}"/>'
            f'<rect x="134" y="0" width="20" height="72" rx="10" fill="{primary}"/>'
            '<rect x="91" y="10" width="10" height="52" rx="5" fill="#ffd9e6"/>'
            '<rect x="139" y="10" width="10" height="52" rx="5" fill="#ffd9e6"/>'
        )
    if species == "dragon":
        return (
            f'<polygon points="86,46 92,12 104,48" fill="{accent}"/>'
            f'<polygon points="154,46 148,12 136,48" fill="{accent}"/>'
        )
    if species == "robot":
        return (
            f'<rect x="116" y="6" width="8" height="26" rx="4" fill="{accent}"/>'
            f'<circle cx="120" cy="8" r="7" fill="{accent}"/>'
        )
    return ""  # slime 没有耳朵


def _body(species: str, primary: str) -> str:
    if species == "robot":
        return f'<rect x="60" y="72" width="120" height="118" rx="26" fill="{primary}"/>'
    if species == "slime":
        return (
            f'<path d="M60 182 Q60 92 120 92 Q180 92 180 182 '
            f'Q150 178 120 186 Q90 178 60 182 Z" fill="{primary}"/>'
        )
    return f'<ellipse cx="120" cy="134" rx="66" ry="60" fill="{primary}"/>'


def _face(accent: str) -> str:
    eyes = (
        '<g class="pet-eyes">'
        '<circle cx="98" cy="128" r="9" fill="#1f2430"/>'
        '<circle cx="142" cy="128" r="9" fill="#1f2430"/>'
        '<circle cx="101" cy="125" r="3" fill="#ffffff"/>'
        '<circle cx="145" cy="125" r="3" fill="#ffffff"/>'
        "</g>"
    )
    cheeks = (
        f'<circle cx="86" cy="148" r="7" fill="{accent}" opacity="0.5"/>'
        f'<circle cx="154" cy="148" r="7" fill="{accent}" opacity="0.5"/>'
    )
    mouth = (
        '<path d="M112 152 Q120 160 128 152" stroke="#1f2430" '
        'stroke-width="3" fill="none" stroke-linecap="round"/>'
    )
    return eyes + cheeks + mouth


def build_svg(spec: dict[str, Any]) -> str:
    palette = spec["palette"]
    primary = palette["primary"]
    secondary = palette["secondary"]
    accent = palette["accent"]
    species = spec["species"]
    bounce = spec.get("bounce_seconds", 1.6)
    blink = spec.get("blink_seconds", 4.0)
    label = escape(f'{spec.get("name", "桌宠")} 的桌宠形象')

    style = (
        "<style>"
        f".pet-root{{transform-origin:center;animation:pet-bounce {bounce}s ease-in-out infinite;}}"
        ".pet-eyes{transform-box:fill-box;transform-origin:center;"
        f"animation:pet-blink {blink}s ease-in-out infinite;}}"
        "@keyframes pet-bounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}"
        "@keyframes pet-blink{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(0.1)}}"
        "</style>"
    )

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" '
        f'width="240" height="240" role="img" aria-label="{label}" data-species="{species}">'
        f"{style}"
        f'<rect x="8" y="8" width="224" height="224" rx="36" fill="{secondary}" opacity="0.35"/>'
        '<g class="pet-root">'
        f"{_ears(species, primary, accent)}"
        f"{_body(species, primary)}"
        f"{_face(accent)}"
        "</g>"
        "</svg>"
    )
