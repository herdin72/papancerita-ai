import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import generate, mock_generate


def test_mock_shape():
    out = mock_generate("kenapa garam dulu dipakai jadi gaji", "fakta", 45)
    assert out["mode"] == "mock"
    assert len(out["scenes"]) == 5
    assert all(s["visual_prompt_en"] and s["dialogue"] for s in out["scenes"])
    assert out["hook"] and out["caption"] and out["qc_checklist"]


def test_duration_scenes():
    assert len(mock_generate("x", "edukasi", 30)["scenes"]) == 4
    assert len(mock_generate("x", "keluarga", 60)["scenes"]) == 6
    assert mock_generate("x", "keluarga", 60)["cast"] == ["Rina", "Budi", "Aibou"]


def test_generate_without_key_is_mock(monkeypatch=None):
    import os
    os.environ.pop("GEMINI_API_KEY", None)
    assert generate({"idea": "cicak nempel di dinding"})["mode"] == "mock"


if __name__ == "__main__":
    test_mock_shape(); test_duration_scenes(); test_generate_without_key_is_mock()
    print("OK 3 tes lolos")


def test_character_sheet_consistent():
    out = mock_generate("kentongan bunyi sendiri", "horor", 45)
    names = [c["name"] for c in out["character_sheet"]]
    assert names == out["cast"] == ["Nara", "Bimo"]
    assert all("Nara" in s["visual_prompt_en"] for s in out["scenes"])
