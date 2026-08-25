from deskpet.generator import STAT_KEYS, generate_pet


def test_generation_is_deterministic():
    a = generate_pet("阿咪", "cat", "活泼好奇")
    b = generate_pet("阿咪", "cat", "活泼好奇")
    assert a == b


def test_stats_stay_within_bounds():
    pet = generate_pet("能量怪", "dog", "活泼 元气 话痨 好奇 粘人")
    for key in STAT_KEYS:
        assert 0 <= pet["stats"][key] <= 100


def test_energetic_prompt_raises_energy_over_calm():
    energetic = generate_pet("同名", "cat", "活泼元气")
    calm = generate_pet("同名", "cat", "安静慵懒")
    assert energetic["stats"]["energy"] > calm["stats"]["energy"]
    assert "活泼" in energetic["matched_traits"]


def test_chatty_keyword_is_detected():
    pet = generate_pet("话匣子", "fox", "特别话痨")
    assert "话痨" in pet["matched_traits"]
    assert pet["stats"]["chattiness"] >= 60


def test_unknown_species_falls_back_to_default():
    pet = generate_pet("测试", "unicorn", "")
    assert pet["species"] == "cat"
    assert pet["species_label"] == "猫咪"


def test_empty_name_gets_placeholder():
    pet = generate_pet("", "slime", "")
    assert pet["name"] == "无名桌宠"


def test_palette_is_hex_colors():
    palette = generate_pet("配色", "robot", "")["palette"]
    for key in ("primary", "secondary", "accent"):
        value = palette[key]
        assert value.startswith("#") and len(value) == 7
        int(value[1:], 16)  # 必须是合法十六进制


def test_energetic_pet_bounces_faster():
    energetic = generate_pet("弹跳", "cat", "活泼元气好动")
    calm = generate_pet("弹跳", "cat", "安静慵懒")
    assert energetic["bounce_seconds"] < calm["bounce_seconds"]
