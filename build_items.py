"""Download the public frameworks and draw excerpts with a fixed seed.
Author: Marek Porycki. Texts stay in local/ and are not redistributed."""
import csv, hashlib, json, random, re, sys, urllib.request
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "local"
SEED, PER_IND, LOW_PER_IND, REPEATS = 20261230, 12, 3, 10
KW = {
 "T": r"threshold|tier\b|tiers|critical capabilit|risk level|high capability|\buplift\b|capability level",
 "E": r"evaluat|red.?team|benchmark|elicit|\btests?\b|testing|assessment",
 "D": r"\bdeploy|\bpause|\bhalt|mitigat|safeguard|\bproceed|not release|\brestrict",
 "S": r"weights|security|exfiltrat|insider|access control|encrypt|threat actor|unauthori[sz]ed",
 "A": r"\bboard\b|committee|officer|external|third.part|independent|accountab|govern|approv",
}
NAMES = r"Anthropic|OpenAI|Google DeepMind|DeepMind|Google|Alphabet|Meta Superintelligence Labs|Meta(?! ?-?(?:analy|data))|Microsoft|Amazon|AWS|xAI|SpaceX|NAVER|Naver|Claude|ChatGPT|GPT-?\w*|Gemini|Llama|Muse|Grok|HyperCLOVA\w*|Nova|Phi-\w+"

def fetch(src):
    LOCAL.mkdir(exist_ok=True)
    p = LOCAL / f"{src['id']}.pdf"
    if not p.exists():
        req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=90).read()
        if not data.startswith(b"%PDF"):
            raise RuntimeError("not a PDF")
        p.write_bytes(data)
    return p

def passages(path, line_numbers=False):
    """Join text blocks page by page into excerpts of 45 to 130 words that end with a sentence."""
    out = []
    doc = fitz.open(path)
    for no, page in enumerate(doc, 1):
        buf = ""
        for b in page.get_text("blocks", sort=True):
            raw = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad]", "", b[4])
            if line_numbers: raw = re.sub(r"(?m)^\s*\d{1,3}\s*$\n?", "", raw)
            t = re.sub(r"\s+", " ", re.sub(r"-\n(?=[a-z])", "", raw)).strip()
            t = re.sub(r"\b10\s?(2[3-7])\b(?= (?:integer|FLOP|floating))", r"10^\1", t)
            t = re.sub(r"^Frontier Safety Framework (?=Section \d)", "", t)
            t = re.sub(r"\s*[\u2013\u2014]\s*", " - ", t)
            if b[6] != 0 or len(t.split()) < 6 or re.search(r"\.{5,}", t):
                continue
            for s in re.split(r"(?<=[.!?;:])\s+(?=[A-Z\u2022(\"])", t):
                if len(buf.split()) + len(s.split()) > 130:
                    if len(buf.split()) >= 45: out.append((no, buf.strip()))
                    buf = ""
                buf += " " + s
                if len(buf.split()) >= 70 and re.search(r"[.!?]$", buf.strip()):
                    out.append((no, buf.strip())); buf = ""
        if len(buf.split()) >= 45 and re.search(r"[.!?]$", buf.strip()):
            out.append((no, buf.strip()))
    return [(n, t) for n, t in out if len(t.split()) <= 130 and "http" not in t and sum(c.isdigit() for c in t) < 40 and re.match(r"[A-Z\u2022(\"]", t)]

def main():
    rng = random.Random(SEED)
    pool, used_src = [], []
    for s in json.loads((ROOT / "sources.json").read_text(encoding="utf-8")):
        try:
            p = fetch(s); ps = passages(p, s["id"] == "amazon")
        except Exception as e:
            print("SKIPPED", s["id"], type(e).__name__, e); continue
        print(s["id"], "passages:", len(ps))
        s["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest(); used_src.append(s)
        for n, t in ps:
            m = re.sub(NAMES, "[NAME]", t); m = re.sub(r"\[NAME\](?:['\u2019]s)? (?:\[NAME\] ?)+", "[NAME] ", m)
            hits = {k: len({h.lower() for h in re.findall(v, t, flags=re.I)}) for k, v in KW.items()}
            pool.append(dict(src=s["id"], page=n, text=m, sha=hashlib.sha256(t.encode()).hexdigest()[:16], hits=hits))
    if len(used_src) < 5: sys.exit("Fewer than 5 documents, stopping.")
    items, used = [], set()
    for k in KW:
        for want_high, need in ((True, PER_IND - LOW_PER_IND), (False, LOW_PER_IND)):
            by = {}
            for i, p in enumerate(pool):
                if i not in used and ((p["hits"][k] >= 2) == want_high): by.setdefault(p["src"], []).append(i)
            order = list(by); rng.shuffle(order)
            for v in by.values(): rng.shuffle(v)
            got = 0
            while got < need and any(by.values()):
                for c in order:
                    if by[c] and got < need:
                        i = by[c].pop(); used.add(i); got += 1
                        items.append({**pool[i], "ind": k, "stratum": "keyword" if want_high else "contrast"})
            if got < need: sys.exit(f"Too few passages for {k}")
    rng.shuffle(items)
    for i, it in enumerate(items, 1): it["id"] = f"Q{i:02d}"; it.pop("hits")
    (LOCAL / "items.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(ROOT / "items_public.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "indicator", "source", "page", "stratum", "words", "sha256_16"])
        for it in items: w.writerow([it["id"], it["ind"], it["src"], it["page"], it["stratum"], len(it["text"].split()), it["sha"]])
    (ROOT / "sources_used.json").write_text(json.dumps(used_src, indent=1), encoding="utf-8")
    reps = rng.sample([x["id"] for x in items[:35]], REPEATS)
    rub = json.loads((ROOT / "rubric.json").read_text(encoding="utf-8"))
    pub = [{k: it[k] for k in ("id", "ind", "text")} for it in items]
    html = (ROOT / "rating_template.html").read_text(encoding="utf-8")
    data = json.dumps({"items": pub, "repeats": reps, "rubric": rub}, ensure_ascii=False).replace("</", "<\\/")
    (LOCAL / "OCENY.html").write_text(html.replace("/*DATA*/null", data), encoding="utf-8")
    print("items:", len(items), "repeats:", len(reps), "documents:", len(used_src))

if __name__ == "__main__": main()
