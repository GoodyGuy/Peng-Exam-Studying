"""Build index.html (one self-contained file) from src/. Run: python build.py

src/app.html        page shell, styles and app code
src/guide.json      exam facts, syllabus areas, reference links
src/content/*.html  the written study notes: exam.html, area-<id>.html, page-<key>.html
src/slides/*.json   practice questions covering each concept the course slides test, reworded
src/overrides.json  per-question corrections applied on top of src/slides
src/extra/*.json    extra questions written from the Act, Regulation 941 and the syllabus
"""
import glob, json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def build():
    guide = load(SRC / "guide.json")
    text = lambda name: (SRC / "content" / name).read_text(encoding="utf-8")
    guide["exam"]["html"] = text("exam.html") + text("strategy.html")
    for a in guide["areas"]:
        a["html"] = text(f"area-{a['id']}.html")
    for key, pg in guide["pages"].items():
        # each <h2> in a page file starts a new sheet
        parts = re.split(r"<h2>(.*?)</h2>", text(f"page-{key}.html"))
        pg["sections"] = [{"h": parts[i], "html": parts[i + 1]} for i in range(1, len(parts), 2)]
    areas = {a["id"] for a in guide["areas"]}
    overrides = load(SRC / "overrides.json") if (SRC / "overrides.json").exists() else {}
    questions, used = [], set()

    for f in sorted(glob.glob(str(SRC / "slides" / "part*.json"))):
        d = load(f)
        part, seen = d["part"], {}
        for q in d["questions"]:
            slide = q["slide"]
            seen[slide] = seen.get(slide, 0) + 1
            qid = f"P{part}S{slide}" + ("" if seen[slide] == 1 else "abcdef"[seen[slide] - 1])
            item = {"id": qid, "src": "slides", "part": part, "slide": slide}
            item.update({k: q[k] for k in ("area", "topic", "q", "o", "a", "why", "hint", "refs") if k in q})
            # slides carry no answer key; the app labels the contested ones as debatable
            if q.get("confidence") == "low" or (q.get("confidence") == "medium" and re.search(
                    r"defensible|runner-up|arguabl|no option", q.get("flag") or "", re.I)):
                item["doubt"] = 1
            o = overrides.get(qid, {})
            if o:
                used.add(qid)
            if o.get("drop"):
                continue
            item.update({k: v for k, v in o.items() if k != "note"})
            questions.append(item)

    for f in sorted(glob.glob(str(SRC / "extra" / "*.json"))):
        for i, q in enumerate(load(f)):
            q = dict(q)
            q.setdefault("id", f"X-{Path(f).stem}-{i + 1}")
            q["src"] = "extra"
            q.setdefault("refs", [])
            # my extras were written with the answer mostly in slot B or C: shuffle once, repeatably.
            # Slide questions keep the slide's own option order.
            if not any(re.search(r"above|both|all of|none of", x, re.I) for x in q["o"]):
                right = q["o"][q["a"]]
                random.Random(q["id"]).shuffle(q["o"])
                q["a"] = q["o"].index(right)
            questions.append(q)

    # self-check: a broken question must stop the build, not reach the quiz
    errs, ids = [], set()
    for q in questions:
        w = q["id"]
        if w in ids: errs.append(f"{w}: duplicate id")
        ids.add(w)
        if q.get("area") not in areas: errs.append(f"{w}: unknown area {q.get('area')!r}")
        if not q.get("q", "").strip(): errs.append(f"{w}: empty question")
        if not isinstance(q.get("o"), list) or len(q["o"]) < 2 or any(not str(x).strip() for x in q["o"]): errs.append(f"{w}: bad options")
        elif not isinstance(q.get("a"), int) or not 0 <= q["a"] < len(q["o"]): errs.append(f"{w}: answer index out of range")
        if isinstance(q.get("o"), list) and len(set(q["o"])) != len(q["o"]): errs.append(f"{w}: two options are identical")
        if len(q.get("why", "")) < 20: errs.append(f"{w}: missing reasoning")
        if not q.get("topic"): errs.append(f"{w}: missing topic")
        for r in q.get("refs", []):
            if r.split(":")[0] not in guide["sources"]: errs.append(f"{w}: unknown reference {r!r}")
    for k in overrides:
        if k not in used: errs.append(f"override for unknown question {k}")
    if errs:
        sys.exit("BUILD FAILED\n" + "\n".join(errs))

    data = dict(guide, questions=questions)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (SRC / "app.html").read_text(encoding="utf-8")
    assert "/*__DATA__*/null" in html
    (ROOT / "index.html").write_text(html.replace("/*__DATA__*/null", blob), encoding="utf-8", newline="\n")
    by = {}
    for q in questions:
        by[q["area"]] = by.get(q["area"], 0) + 1
    print(f"index.html built: {len(questions)} questions "
          f"({sum(q['src'] == 'slides' for q in questions)} slides, {sum(q['src'] != 'slides' for q in questions)} extra), "
          f"By area: {dict(sorted(by.items()))}")


if __name__ == "__main__":
    build()
