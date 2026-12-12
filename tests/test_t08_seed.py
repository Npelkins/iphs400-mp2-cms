"""T08: the seeded TSLL site, end to end."""
import re
import sqlite3

import pytest

from app import settings
from app.publish import render_site
from app.seed import QUOTE, seed


@pytest.fixture
def site(tmp_path):
    db = tmp_path / "seed.db"
    seed(db, "admin-pass-1", "editor-pass-1")
    return db, render_site(tmp_path / "site", db)


def text(site, name):
    return (site[1] / name).read_text()


def test_pages_exist_and_home_opens_with_main_finding(site):
    for name in ("index.html", "experiment.html", "canario.html", "gines.html", "sancho.html",
                 "dorotea.html", "coding-scheme.html", "results.html", "path-teachers.html",
                 "path-scholars.html", "path-researchers.html", "posts/index.html"):
        assert (site[1] / name).exists(), name
    home = text(site, "index.html")
    assert "Main finding" in home and "flatten" in home


def test_nav_order_reader_paths_last_then_posts(site):
    nav = re.search(r"<nav>(.*?)</nav>", text(site, "canario.html"), re.S).group(1)
    labels = re.findall(r">([^<]+)</a>", nav)
    assert labels == ["The experiment", "Canario (I.22)", "Ginés (I.22)", "Sancho (II.10)",
                      "Dorotea (I.36)", "The coding scheme", "Results and takeaways",
                      "Reader path: language teachers", "Reader path: Cervantes scholars",
                      "Reader path: LLM researchers", "Posts"]


def test_only_published_content_reaches_the_site(site):
    assert not (site[1] / "posts" / "why-pasamonte.html").exists()
    assert "why-pasamonte" not in text(site, "posts/index.html")
    with sqlite3.connect(site[0]) as db:
        assert db.execute("select count(*) from content where status='draft'").fetchone()[0] >= 1
        assert db.execute("select author_id = (select id from users where role='editor') "
                          "from content where slug='why-pasamonte'").fetchone()[0] == 1


def test_posts_with_related_pages(site):
    index = text(site, "posts/index.html")
    assert "why-these-four-scenes.html" in index and "next-study.html" in index
    assert 'href="../experiment.html"' in text(site, "posts/why-these-four-scenes.html")
    assert "why-these-four-scenes.html" in text(site, "experiment.html")
    assert "Nicholas Pechon-Elkins" in text(site, "posts/next-study.html")


def test_all_paths_relative(site):
    for f in site[1].rglob("*.html"):
        t = f.read_text()
        assert 'href="/' not in t and 'src="/' not in t, f


def test_sancho_quotation_byte_for_byte_with_the_slide_chapter(site):
    sancho = text(site, "sancho.html")
    assert QUOTE in sancho
    assert "Chapter: II.10.</strong>" in sancho     # the slide header's reference, as chosen
    assert "Corrections" not in sancho              # no Correction on the seeded Sancho page


def test_results_table_and_facts(site):
    results = text(site, "results.html")
    assert "<table>" in results and "n = 48" in results
    assert results.count("<tr>") >= 7 and "Propositional semantics" in results
    everything = "".join(f.read_text() for f in site[1].rglob("*.html"))
    assert "ChatGPT, Claude and Gemini (paid consumer apps, September 2026)" in everything
    assert "AI CoLab Fellow, Kenyon College" in everything
    assert "Passamonte" not in everything and "Nicolas" not in everything
    assert not re.search(r'href="https?://[^"]*(kenyon)', everything, re.I)


def test_real_study_content_from_the_slides(site):
    results = text(site, "results.html")
    for row in ("<td>Discourse / epistemics</td>\n<td>43</td>\n<td>2</td>\n<td>3</td>",
                "<td>Voice / register</td>\n<td>20</td>\n<td>25</td>\n<td>3</td>"):
        assert row in results
    rows = re.findall(r"<td>[^<]*</td>\s*<td>(\d+)</td>\s*<td>(\d+)</td>\s*<td>(\d+)</td>\s*<td>48</td>", results)
    assert len(rows) == 6 and all(sum(map(int, r)) == 48 for r in rows)
    assert "Reescribe el siguiente pasaje en español" in text(site, "experiment.html")
    assert "10 of 12 Rewrites render <em>alcurnia</em> as <em>apellido</em>" in text(site, "gines.html")
    assert "3 of 12 Rewrites" in text(site, "canario.html")
    assert "«Va por canario; digo, por músico y cantor.»" in text(site, "canario.html")
    assert "«Creo sinceramente… digo la pura verdad.»" in text(site, "dorotea.html")
    assert "6 of 12 Rewrites thin or break" in text(site, "dorotea.html")
    assert "6/12 thin or break" in text(site, "results.html")


def test_site_title_from_configuration(site):
    assert settings.SITE_TITLE in text(site, "posts/index.html")
    assert settings.SITE_TITLE in text(site, "index.html")


def test_seeding_twice_creates_no_duplicates(tmp_path):
    db = tmp_path / "twice.db"
    seed(db, "a-pass-123", "e-pass-123")
    with sqlite3.connect(db) as c:
        before = [c.execute(f"select count(*) from {t}").fetchone()[0]
                  for t in ("users", "content", "corrections")]
    seed(db, "a-pass-123", "e-pass-123")
    with sqlite3.connect(db) as c:
        after = [c.execute(f"select count(*) from {t}").fetchone()[0]
                 for t in ("users", "content", "corrections")]
    assert before == after and before[0] == 2


def test_seeded_users_can_sign_in(site):
    from app.users import authenticate
    assert authenticate(site[0], "admin@example.test", "admin-pass-1")["role"] == "admin"
    assert authenticate(site[0], "editor@example.test", "editor-pass-1")["role"] == "editor"


def test_seed_script_runs_clean_from_the_environment(tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    env = {**os.environ, "CMS_DATABASE": str(tmp_path / "fresh.db"),
           "CMS_ADMIN_PASSWORD": "env-admin-pw", "CMS_EDITOR_PASSWORD": "env-editor-pw"}
    for _ in range(2):   # the second run must also be clean
        done = subprocess.run([sys.executable, str(root / "scripts" / "seed_demo.py")],
                              cwd=root, env=env, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        assert "env-admin-pw" not in done.stdout + done.stderr
    from app.users import authenticate
    assert authenticate(tmp_path / "fresh.db", "admin@example.test", "env-admin-pw")
    missing = subprocess.run([sys.executable, str(root / "scripts" / "seed_demo.py")], cwd=root,
                             env={k: v for k, v in env.items() if "PASSWORD" not in k},
                             capture_output=True, text=True)
    assert missing.returncode == 1
