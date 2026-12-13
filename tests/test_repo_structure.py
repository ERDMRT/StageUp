"""Ödevin otomatik değerlendirme hattının beklediği repo yapısını doğrular.

Bu testler CI'da her PR'da çalışır; zorunlu bir dosya, başlık veya SUBMISSION.json alanı
silinirse PR kırmızıya düşer ve birleştirilemez.
"""

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PATHS = [
    "SUBMISSION.json",
    "README.md",
    "AGENTS.md",
    "Dockerfile",
    ".env.example",
    ".github/workflows/ci.yml",
    "docs/01_PRD.md",
    "docs/02_ARCHITECTURE.md",
    "docs/03_AI_WORKFLOW.md",
    "docs/04_TEST_REPORT.md",
    "src",
    "tests",
]

REQUIRED_HEADINGS = {
    "docs/01_PRD.md": ["Problem", "Hedef Kitle", "Kullanıcı Hikayeleri", "MVP Kapsamı", "Kapsam Dışı"],
    "docs/02_ARCHITECTURE.md": [
        "Sistem Mimarisi",
        "Veritabanı Şeması (ERD)",
        "API Özeti",
        "Mimari Kararlar (ADR)",
    ],
    "docs/03_AI_WORKFLOW.md": [
        "Kullanılan YZ Araçları",
        "Başarılı Prompt Örnekleri",
        "YZ Hataları ve İnsan Müdahalesi",
    ],
    "docs/04_TEST_REPORT.md": [
        "Test Stratejisi",
        "Çalıştırma Komutları",
        "Test Sonuçları",
        "Bilinen Kısıtlar",
    ],
}

SUBMISSION_KEYS = [
    "project_name",
    "live_url",
    "health_endpoint",
    "repo_url",
    "ci_run_url",
    "demo_video_url",
    "demo_timestamps",
    "tech_stack",
    "ai_tools_used",
    "team_members",
]


@pytest.mark.parametrize("rel_path", REQUIRED_PATHS)
def test_zorunlu_dosya_ve_klasorler_var(rel_path):
    assert (ROOT / rel_path).exists(), f"Zorunlu yol eksik: {rel_path}"


@pytest.mark.parametrize(("doc", "headings"), REQUIRED_HEADINGS.items())
def test_dokumanlarda_zorunlu_basliklar_var(doc, headings):
    text = (ROOT / doc).read_text(encoding="utf-8")
    found = {m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", text, flags=re.MULTILINE)}
    missing = [h for h in headings if h not in found]
    assert not missing, f"{doc} içinde eksik '## ' başlıkları: {missing}"


def test_mimari_dokumaninda_mermaid_ve_iki_adr_var():
    text = (ROOT / "docs/02_ARCHITECTURE.md").read_text(encoding="utf-8")
    assert text.count("```mermaid") >= 2, "Bileşen diyagramı ve ERD için en az 2 Mermaid bloğu gerekli"
    assert len(re.findall(r"^###\s+ADR-\d+", text, flags=re.MULTILINE)) >= 2, "En az 2 ADR gerekli"


def test_submission_json_gecerli_ve_alanlari_tam():
    data = json.loads((ROOT / "SUBMISSION.json").read_text(encoding="utf-8"))
    missing = [k for k in SUBMISSION_KEYS if k not in data]
    assert not missing, f"SUBMISSION.json eksik alanlar: {missing}"
    assert set(data["demo_timestamps"]) >= {
        "live_product_walkthrough",
        "core_logic_and_error_case",
        "ci_cd_and_ai_workflow",
    }
    for member in data["team_members"]:
        assert {"name", "student_id", "github_username", "role"} <= set(member)


@pytest.mark.parametrize("key", ["live_url", "health_endpoint"])
def test_canli_adres_localhost_degil(key):
    url = json.loads((ROOT / "SUBMISSION.json").read_text(encoding="utf-8"))[key]
    assert url.startswith("https://"), f"{key} https ile başlamalı"
    assert "localhost" not in url and "127.0.0.1" not in url, f"{key} localhost olamaz"


def test_env_dosyasi_repoda_yok():
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    leaked = [f for f in tracked if Path(f).name == ".env"]
    assert not leaked, f".env dosyası Git'e eklenmiş: {leaked}"


def test_reviewers_json_tum_ekibi_iceriyor():
    data = json.loads((ROOT / ".github/reviewers.json").read_text(encoding="utf-8"))
    assert {"arda", "hasan", "huseyin", "erdem", "mucahit"} <= set(data)
