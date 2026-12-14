"""Unduh sheet Rekap Survey (tab All) sebagai .xlsx, ambil URL hyperlink, tulis data/survei.csv."""
import csv, io, re, sys, urllib.request
import openpyxl

SHEET_ID = "1y7c8MOI0tdMuYtNSQAgK9XDvKCLIxNvkCXmCfyB36DE"
TAB = "All"
OUT = "data/survei.csv"
URL_RE = re.compile(r'https?://[^"\s,)]+')

def fetch(src):
    if not src.startswith("http"):
        return open(src, "rb").read()
    if True:
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        if not data.startswith(b"PK"):
            sys.exit("Unduhan bukan file .xlsx (sheet mungkin tidak bisa diunduh oleh viewer).")
        return data

def link_of(cell, fcell):
    for c in (cell, fcell):
        if c.hyperlink is not None and c.hyperlink.target:
            return c.hyperlink.target
    v = fcell.value
    if isinstance(v, str):
        m = URL_RE.search(v)
        if m:
            return m.group(0)
    return ""

def text_of(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()

def main(src):
    data = fetch(src)
    wv = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    wf = openpyxl.load_workbook(io.BytesIO(data), data_only=False)
    name = TAB if TAB in wv.sheetnames else wv.sheetnames[0]
    rows = list(wv[name].iter_rows())
    frows = list(wf[name].iter_rows())
    head = [text_of(c.value) for c in rows[0]]
    norm = [re.sub(r"[^a-z0-9]", "", h.lower()) for h in head]
    link_cols = {i for i, h in enumerate(norm) if h.startswith("dokumentasi") or h.startswith("linklokasi")}
    out = [head]
    n_link = 0
    for r, fr in zip(rows[1:], frows[1:]):
        vals = []
        for i, c in enumerate(r[:len(head)]):
            if i in link_cols:
                u = link_of(c, fr[i])
                n_link += bool(u)
                vals.append(u)
            else:
                vals.append(text_of(c.value))
        if any(vals):
            out.append(vals)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    print(f"{len(out)-1} baris, {n_link} link ditulis ke {OUT}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx")
