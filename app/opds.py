"""OPDS catalogs for the book reader (Calibre-Web and the like): feeds read, books downloaded.

The catalogs are in ~/.config/lcdtoy/opds.json:
    [{"name": "books.ibotz.space", "url": "https://books.ibotz.space/opds", "user": "...", "password": "..."}]
user / password - HTTP Basic, asked for on the device (save_login) the first time a catalog says 401, or typed
in a terminal: ssh -t uconsole.local python3 pico2w-toy/app/opds.py login
No pygame here: fetch, parse, download.
"""
import base64
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

CONF = os.path.expanduser("~/.config/lcdtoy/opds.json")
ATOM = "{http://www.w3.org/2005/Atom}"
OS_NS = "{http://a9.com/-/spec/opensearch/1.1/}"
AGENT = "pico2w-toy reader (OPDS)"
TIMEOUT = 25
# what the reader opens, best first: (a part of the link's type, the file's extension)
FORMATS = [("epub", ".epub"), ("fb2+zip", ".fb2.zip"), ("zip-compressed-fb2", ".fb2.zip"), ("fictionbook", ".fb2"),
           ("fb2", ".fb2"), ("text/plain", ".txt"), ("pdf", ".pdf")]


class AuthError(Exception):
    """The catalog wants a login (HTTP 401)."""


def catalogs():
    try:
        with open(CONF) as f:
            cats = json.load(f)
        return [c for c in cats if isinstance(c, dict) and c.get("url")]
    except (OSError, ValueError):
        return []


def save_login(cat, user, password):
    """The login typed on the device into the catalog's entry (the file readable by its owner only)."""
    cats = catalogs()
    for c in cats:
        if c.get("url") == cat.get("url"):
            c["user"], c["password"] = user, password
    cat["user"], cat["password"] = user, password
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    tmp = CONF + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(cats, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CONF)


def _open(cat, url, data=None, timeout=TIMEOUT):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, "Accept": "application/atom+xml, */*"})
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if cat.get("user"):
        tok = base64.b64encode(("%s:%s" % (cat["user"], cat.get("password", ""))).encode()).decode()
        req.add_header("Authorization", "Basic " + tok)
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise AuthError(url) from None
        raise


def fetch(cat, url):
    with _open(cat, url) as r:
        return r.read()


def _text(el, tag):
    x = el.find(ATOM + tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def feed(cat, url):
    """A feed: {"title", "entries": [{"title", "author", "nav", "acq": [(type, url)]}], "next", "search"}."""
    root = ET.fromstring(fetch(cat, url))
    out = {"title": _text(root, "title") or cat.get("name", ""), "entries": [], "next": None, "search": None}
    for link in root.findall(ATOM + "link"):
        rel, typ, href = link.get("rel", ""), link.get("type", ""), link.get("href")
        if not href:
            continue
        href = urllib.parse.urljoin(url, href)
        if rel == "next":
            out["next"] = href
        elif rel == "search" and (out["search"] is None or "atom+xml" in typ):   # a template of its own first
            out["search"] = (typ, href)
    for e in root.findall(ATOM + "entry"):
        ent = {"title": _text(e, "title"), "author": "", "nav": None, "acq": []}
        a = e.find(ATOM + "author")
        if a is not None:
            ent["author"] = _text(a, "name")
        for link in e.findall(ATOM + "link"):
            rel, typ, href = link.get("rel", ""), link.get("type", ""), link.get("href")
            if not href:
                continue
            href = urllib.parse.urljoin(url, href)
            if rel.startswith("http://opds-spec.org/acquisition"):
                ent["acq"].append((typ, href))
            elif "atom+xml" in typ and not rel.startswith("http://opds-spec.org/image") and ent["nav"] is None:
                ent["nav"] = href
        if ent["acq"] or ent["nav"]:
            out["entries"].append(ent)
    return out


def search_url(cat, search, terms):
    """The URL of a search: an OpenSearch description is read for its template, or the link is one."""
    typ, href = search
    template = href
    if "opensearchdescription" in typ:
        root = ET.fromstring(fetch(cat, href))
        for u in root.findall(OS_NS + "Url"):
            if "atom+xml" in u.get("type", "") or not template or template == href:
                template = urllib.parse.urljoin(href, u.get("template", ""))
    q = urllib.parse.quote(terms)
    return template.replace("{searchTerms}", q).replace("{searchTerms?}", q).replace("{startPage?}", "1") \
        .replace("{startIndex?}", "0").replace("{count?}", "")


def best(acq):
    """The link of the format the reader handles best: (url, extension), or None."""
    for part, ext in FORMATS:
        for typ, href in acq:
            if part in typ.lower():
                return href, ext
    return None


def download(cat, url, path, progress=None):
    """The book saved to path (through a .part file); progress(bytes) as it comes."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    got = 0
    with _open(cat, url) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(65536)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
            if progress:
                progress(got)
    os.replace(tmp, path)
    return settle(path)


BOOK_EXTS = (".fb2.zip", ".zip", ".epub", ".fb2", ".pdf", ".txt")


def settle(path):
    """The file named for what it really is (Calibre-Web sends plain FB2 as fb2+zip); a PDF in a ZIP taken
    out of it (the reader opens FB2 / EPUB / TXT in a ZIP itself). The final path."""
    base = path
    for ext in BOOK_EXTS:
        if base.lower().endswith(ext):
            base = base[:-len(ext)]
            break
    with open(path, "rb") as f:
        head = f.read(4096)
    new = path
    if head.startswith(b"PK") and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            low = [n.lower() for n in names]
            if "META-INF/container.xml" in names:
                new = base + ".epub"
            elif not any(n.endswith((".fb2", ".epub", ".txt")) for n in low) and any(n.endswith(".pdf") for n in low):
                pdf = names[[n.endswith(".pdf") for n in low].index(True)]
                with z.open(pdf) as src, open(base + ".pdf", "wb") as dst:
                    while True:
                        chunk = src.read(65536)
                        if not chunk:
                            break
                        dst.write(chunk)
                os.remove(path)
                return base + ".pdf"
            elif not path.lower().endswith(".zip"):
                new = base + ".zip"
    elif b"<FictionBook" in head:
        new = base + ".fb2"
    elif head.startswith(b"%PDF"):
        new = base + ".pdf"
    if new != path:
        os.replace(path, new)
    return new


# ---------------------------------------------------------------- the shared place in a book

# calibre-reader (the browser's reader beside Calibre-Web, /reader/api/pos/<id>) keeps one place a book for the
# family - the browser, the phone (AlReaderX) and Kira: GET - where to go on ({src, t, quote, frac, ...}),
# POST {quote, frac, span, fmt} - ours. The same login as the catalog (nginx lets the OPDS password in there).

def book_id(href):
    """Calibre's id of a book from its download link (Calibre-Web: /opds/download/<id>/<format>/)."""
    m = re.search(r"/download/(\d+)/", href)
    return int(m[1]) if m else None


def pos_url(cat, bid):
    u = urllib.parse.urlsplit(cat["url"])
    return "%s://%s/reader/api/pos/%d" % (u.scheme, u.netloc, bid)


def get_pos(cat, bid, timeout=6):
    with _open(cat, pos_url(cat, bid), timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def put_pos(cat, bid, rec, timeout=6):
    with _open(cat, pos_url(cat, bid), json.dumps(rec, ensure_ascii=False).encode(), timeout) as r:
        return json.loads(r.read() or b"{}")


def safe_name(s, limit=80):
    s = "".join(c if c.isalnum() or c in " -_.,()" else "_" for c in s).strip(" ._")
    return (s or "book")[:limit]


if __name__ == "__main__":
    # the login typed in a terminal, e.g. from a PC: ssh -t uconsole.local python3 pico2w-toy/app/opds.py login
    import getpass
    import sys
    if sys.argv[1:2] != ["login"]:
        sys.exit("usage: opds.py login [name or url]")
    cats = catalogs()
    want = sys.argv[2] if len(sys.argv) > 2 else None
    cats = [c for c in cats if not want or want in (c.get("name"), c.get("url"))]
    if not cats:
        sys.exit("no such catalog in " + CONF)
    cat = cats[0]
    name = cat.get("name") or cat["url"]
    user = input("Логін (%s)%s: " % (name, " [%s]" % cat["user"] if cat.get("user") else "")) or cat.get("user", "")
    password = getpass.getpass("Пароль: ")
    save_login(cat, user, password)
    try:
        f = feed(cat, cat["url"])
        print("Готово: каталог «%s» відкрився (%d розділів)." % (f["title"] or name, len(f["entries"])))
    except AuthError:
        sys.exit("Не пустило: невірний логін або пароль (збережено, спробуйте ще раз).")
    except Exception as e:
        sys.exit("Збережено, але каталог не відкрився: %s" % e)
