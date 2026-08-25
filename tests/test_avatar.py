from deskpet.avatar import build_svg
from deskpet.generator import SPECIES, generate_pet


def test_svg_is_wellformed_and_tagged():
    spec = generate_pet("画画", "cat", "活泼")
    svg = build_svg(spec)
    assert svg.startswith("<svg")
    assert svg.strip().endswith("</svg>")
    assert 'data-species="cat"' in svg
    assert spec["palette"]["primary"] in svg


def test_svg_reflects_species():
    for species in SPECIES:
        svg = build_svg(generate_pet("形象", species, ""))
        assert f'data-species="{species}"' in svg


def test_svg_escapes_name_in_label():
    spec = generate_pet("<script>", "cat", "")
    svg = build_svg(spec)
    assert "<script>" not in svg
    assert "&lt;script&gt;" in svg
