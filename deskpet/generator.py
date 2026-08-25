"""桌宠生成核心逻辑。

给定「名字 + 物种 + 性格描述」，用可复现的方式（对输入做哈希取种子）
推导出：数值属性、性格标签、配色、问候语与动画节奏。
没有任何外部调用或随机数——同样的输入永远得到同样的桌宠。
"""

from __future__ import annotations

import colorsys
import hashlib
from dataclasses import asdict, dataclass, field
from typing import Any

SPECIES: dict[str, dict[str, str]] = {
    "cat": {"label": "猫咪", "emoji": "🐱"},
    "dog": {"label": "小狗", "emoji": "🐶"},
    "dragon": {"label": "小龙", "emoji": "🐲"},
    "slime": {"label": "史莱姆", "emoji": "🟢"},
    "robot": {"label": "机器人", "emoji": "🤖"},
    "bunny": {"label": "兔子", "emoji": "🐰"},
    "fox": {"label": "狐狸", "emoji": "🦊"},
}

DEFAULT_SPECIES = "cat"

STAT_KEYS = ("energy", "friendliness", "curiosity", "chattiness")

# 关键词 -> 属性增减。命中即调整对应属性（含中英文常见写法）。
TRAIT_KEYWORDS: list[tuple[tuple[str, ...], dict[str, int]]] = [
    (("活泼", "元气", "精力", "好动", "energetic", "hyper"), {"energy": 25, "chattiness": 8}),
    (("安静", "慵懒", "内向", "懒", "calm", "sleepy", "lazy"), {"energy": -25}),
    (("粘人", "黏人", "亲人", "friendly", "clingy"), {"friendliness": 25}),
    (("高冷", "傲娇", "独立", "aloof", "cool"), {"friendliness": -20, "chattiness": -10}),
    (("好奇", "爱探索", "curious", "explore"), {"curiosity": 25}),
    (("话痨", "健谈", "多话", "chatty", "talkative"), {"chattiness": 28}),
    (("胆小", "害羞", "shy", "timid"), {"friendliness": -8, "curiosity": -12}),
    (("聪明", "机灵", "smart", "clever"), {"curiosity": 15}),
]

GREETINGS = [
    "{name}：今天也要元气满满哦！",
    "{name}：一起摸摸鱼吧～",
    "{name}：需要我陪你写代码吗？",
    "{name}：记得多喝水，少熬夜。",
    "{name}：主人，抱抱我嘛。",
    "{name}：又是想你的一天。",
]


def _clamp(value: int) -> int:
    return max(0, min(100, value))


def _seed_int(name: str, species: str, prompt: str) -> int:
    raw = f"{name.strip().lower()}|{species}|{prompt.strip().lower()}"
    return int(hashlib.sha256(raw.encode("utf-8")).hexdigest(), 16)


def _base_stats(seed: int) -> dict[str, int]:
    """从种子推导 35~80 的基础属性，给关键词调整留出空间。"""
    stats: dict[str, int] = {}
    cursor = seed
    for key in STAT_KEYS:
        cursor, remainder = divmod(cursor, 46)
        stats[key] = 35 + remainder  # 35..80
    return stats


def _apply_keywords(stats: dict[str, int], prompt: str) -> list[str]:
    low = prompt.lower()
    matched: list[str] = []
    for words, deltas in TRAIT_KEYWORDS:
        for word in words:
            if word.lower() in low:
                matched.append(word)
                for key, delta in deltas.items():
                    stats[key] = _clamp(stats[key] + delta)
                break
    return matched


def _hsl_hex(hue: float, saturation: float, lightness: float) -> str:
    r, g, b = colorsys.hls_to_rgb(hue, lightness, saturation)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def _palette(seed: int) -> dict[str, str]:
    hue = (seed % 360) / 360.0
    return {
        "primary": _hsl_hex(hue, 0.62, 0.60),
        "secondary": _hsl_hex((hue + 0.5) % 1.0, 0.55, 0.74),
        "accent": _hsl_hex((hue + 1.0 / 12.0) % 1.0, 0.72, 0.52),
    }


def _personality(stats: dict[str, int]) -> str:
    labels: list[str] = []
    if stats["energy"] >= 66:
        labels.append("元气满满")
    elif stats["energy"] <= 33:
        labels.append("慵懒安静")
    if stats["friendliness"] >= 66:
        labels.append("热情粘人")
    elif stats["friendliness"] <= 33:
        labels.append("高冷独立")
    if stats["curiosity"] >= 66:
        labels.append("充满好奇")
    if stats["chattiness"] >= 66:
        labels.append("话痨")
    elif stats["chattiness"] <= 33:
        labels.append("沉默寡言")
    return "、".join(labels) if labels else "温和平衡"


def _greeting(seed: int, name: str) -> str:
    return GREETINGS[seed % len(GREETINGS)].format(name=name)


@dataclass
class PetSpec:
    name: str
    species: str
    species_label: str
    emoji: str
    prompt: str
    seed: str
    stats: dict[str, int]
    personality: str
    palette: dict[str, str]
    greeting: str
    matched_traits: list[str] = field(default_factory=list)
    bounce_seconds: float = 1.6
    blink_seconds: float = 4.0


def generate_pet(name: str, species: str = DEFAULT_SPECIES, prompt: str = "") -> dict[str, Any]:
    name = (name or "").strip() or "无名桌宠"
    species = species if species in SPECIES else DEFAULT_SPECIES
    prompt = prompt or ""

    seed = _seed_int(name, species, prompt)
    stats = _base_stats(seed)
    matched = _apply_keywords(stats, prompt)
    meta = SPECIES[species]

    # 越有活力，跳动越快、眨眼越勤。
    bounce = round(2.4 - stats["energy"] / 100 * 1.6, 2)
    blink = round(5.5 - stats["energy"] / 100 * 2.5, 2)

    spec = PetSpec(
        name=name,
        species=species,
        species_label=meta["label"],
        emoji=meta["emoji"],
        prompt=prompt,
        seed=format(seed % (16 ** 12), "012x"),
        stats=stats,
        personality=_personality(stats),
        palette=_palette(seed),
        greeting=_greeting(seed, name),
        matched_traits=matched,
        bounce_seconds=bounce,
        blink_seconds=blink,
    )
    return asdict(spec)
