"""UI layer for RetailDeep: theme tokens, CSS and small HTML builders.

Nothing here touches the model, the data or Streamlit state, so it can be
previewed in a plain browser (see preview_ui.py) and reused from app.py.
"""
import base64
import io
import os
from functools import lru_cache
from html import escape

from PIL import Image

from recommend import image as catalog_image, emoji, names, info, off, catalog, HIDDEN

try:  # plotly is optional: without it the category rank falls back to HTML bars
    import plotly.graph_objects as go
except Exception:  # pragma: no cover
    go = None

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_FILE = os.path.join(HERE, 'static', 'fonts', 'Cairo.woff2')

# ---------------------------------------------------------------- tokens ----
# Colours are taken from the BFCAI template: navy + cyan on a light-blue field,
# and the dark variant from color.png.
LIGHT = {
    'page': 'linear-gradient(135deg,#f4f8ff 0%,#dce9fb 55%,#bcd5f4 100%)',
    'surface': '#ffffff', 'surface2': '#eef4fc', 'text': '#0b2547', 'muted': '#556a88',
    'line': 'rgba(10,50,110,.14)', 'accent': '#06b6d4', 'ink': '#0e7490', 'bar': '#a9bfdc',
    'ok': '#12803a', 'okbg': 'rgba(18,128,58,.12)', 'warn': '#b45309', 'warnbg': 'rgba(245,158,11,.14)',
    'err': '#b42318', 'errbg': 'rgba(220,38,38,.10)',
    'shadow': '0 1px 2px rgba(8,40,90,.06),0 10px 26px rgba(8,40,90,.08)',
}
DARK = {
    'page': 'linear-gradient(135deg,#00152f 0%,#002250 55%,#00386f 100%)',
    'surface': '#0b2551', 'surface2': '#12326a', 'text': '#eaf3ff', 'muted': '#9fb6d6',
    'line': 'rgba(150,200,255,.2)', 'accent': '#22d3ee', 'ink': '#67e8f9', 'bar': '#46618c',
    'ok': '#4ade80', 'okbg': 'rgba(74,222,128,.14)', 'warn': '#fbbf24', 'warnbg': 'rgba(251,191,36,.14)',
    'err': '#fca5a5', 'errbg': 'rgba(248,113,113,.14)',
    'shadow': '0 1px 2px rgba(0,0,0,.3),0 10px 26px rgba(0,0,0,.3)',
}


def _vars(t):
    return ''.join(f'--{k}:{v};' for k, v in t.items())


def theme_vars(theme):
    """theme = 'light' | 'dark' | None. None follows the OS setting."""
    if theme == 'dark':
        return ':root{' + _vars(DARK) + '}'
    if theme == 'light':
        return ':root{' + _vars(LIGHT) + '}'
    return ':root{' + _vars(LIGHT) + '}@media (prefers-color-scheme: dark){:root{' + _vars(DARK) + '}}'


def font_css():
    if os.path.exists(FONT_FILE):  # self-hosted (see README_UI.md)
        return ("@font-face{font-family:'Cairo';src:url('app/static/fonts/Cairo.woff2') format('woff2');"
                "font-weight:200 900;font-display:swap}")
    return "@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');"


# ------------------------------------------------------------------- css ----
BASE_CSS = r"""
:root{--font:'Cairo','Noto Naskh Arabic','Segoe UI',Tahoma,Arial,sans-serif}
.stApp{background:var(--page);background-attachment:fixed;color:var(--text)}
header[data-testid="stHeader"]{background:transparent}
.stApp :is(h1,h2,h3,h4,p,li,label,button,input,textarea,summary,small,[role="option"],[data-baseweb="tab"]){font-family:var(--font)}
.stApp :is(p,label,li,h1,h2,h3,h4,summary){color:var(--text)}
.stApp bdi,.rd bdi{unicode-bidi:isolate}

/* ---- RTL for the whole main area + sidebar + portals (dropdowns, toasts) ---- */
[data-testid="stMainBlockContainer"],.block-container,[data-testid="stSidebarContent"]{direction:rtl;text-align:right}
[data-testid="stMainBlockContainer"],.block-container{max-width:1240px;padding:1.4rem 1.6rem 3rem}
:is([data-testid="stSelectbox"],[data-testid="stRadio"],[data-testid="stFileUploader"],[data-testid="stCameraInput"],
    [data-testid="stTabs"],[data-testid="stExpander"],[data-testid="stAlert"],[data-testid="stCode"]){direction:rtl;text-align:right}
[data-testid="stCode"],[data-testid="stCode"] *{direction:ltr;text-align:left}
div[data-baseweb="popover"],ul[role="listbox"],[data-testid="stToast"]{direction:rtl;text-align:right}
div[data-baseweb="select"] *{text-align:right}
[data-testid="stWidgetLabel"] p{width:100%;text-align:right;font-weight:600}

/* ---- widgets ---- */
div[data-baseweb="select"]>div{border-radius:12px;background:var(--surface);border-color:var(--line)}
[data-testid="stFileUploaderDropzone"]{direction:rtl;border-radius:14px;background:var(--surface);border:1.5px dashed var(--line)}
[data-testid="stFileUploaderDropzoneInstructions"] *{font-size:0!important}
[data-testid="stFileUploaderDropzoneInstructions"]::after{content:"اسحب الصورة هنا أو اختارها من جهازك";font-size:.95rem;color:var(--muted)}
[data-testid="stFileUploaderDropzone"] button{font-size:0!important}
[data-testid="stFileUploaderDropzone"] button::after{content:"اختار صورة";font-size:.95rem}
[data-testid="stCameraInput"] img{display:none}
[data-testid="stCameraInput"] video,[data-testid="stCameraInput"]>div{border-radius:14px}
.stButton>button{width:100%;border-radius:12px;font-weight:700;border:1.5px solid var(--accent);background:var(--surface);color:var(--text);min-height:44px}
.stButton>button:hover{background:var(--surface2);border-color:var(--accent);color:var(--text)}
.stButton>button:focus-visible,[data-baseweb="tab"]:focus-visible,[data-testid="stRadio"] label:focus-within{outline:3px solid var(--accent);outline-offset:2px}
[data-testid="stRadio"] [role="radiogroup"]{gap:.4rem .5rem}
[data-testid="stRadio"] label{padding:6px 14px;border:1px solid var(--line);border-radius:99px;background:var(--surface);margin:0}
[data-testid="stRadio"] label:has(input:checked){border-color:var(--accent);background:var(--surface2)}
[data-testid="stExpander"] details{background:var(--surface);border:1px solid var(--line);border-radius:14px}
[data-testid="stTabs"] [role="tablist"]{gap:.25rem;border-bottom:1px solid var(--line)}
[data-testid="stTabs"] [data-baseweb="tab"]{font-weight:700;padding:.6rem 1rem}
[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"]{color:var(--ink)}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{background:var(--accent)}

/* ---- components ---- */
.rd{direction:rtl;text-align:right;font-family:var(--font);line-height:1.7;color:var(--text)}
.rd .top{display:flex;align-items:center;gap:14px;margin:0 0 14px}
.rd .mark{display:flex;align-items:flex-end;gap:3px;height:30px}
.rd .mark i{display:block;width:7px;border-radius:2px;background:var(--accent)}
.rd .mark i:nth-child(1){height:12px}.rd .mark i:nth-child(2){height:20px}.rd .mark i:nth-child(3){height:30px}
.rd .ttl{font-size:1.6rem;font-weight:800;line-height:1.2}
.rd .sub{color:var(--muted);font-size:.85rem}
.rd .card{background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:16px 18px;margin-bottom:12px}
.rd .hero{background:var(--surface);border-radius:16px;border-top:4px solid var(--accent);box-shadow:var(--shadow);padding:16px 18px;margin:14px 0;
  display:flex;flex-wrap:wrap;gap:16px;align-items:center;animation:rise .35s ease both}
.rd .hero .main{flex:1 1 220px;min-width:0}
.rd .hero .lb{font-size:.82rem;color:var(--muted)}
.rd .hero .nm{font-size:1.7rem;font-weight:800;line-height:1.25;margin:2px 0 8px;overflow-wrap:anywhere}
.rd .meta{display:flex;flex-wrap:wrap;gap:6px 8px}
.rd .tag{display:inline-block;padding:3px 12px;border-radius:99px;background:var(--surface2);border:1px solid var(--line);font-weight:600;font-size:.88rem}
.rd .conf{margin-top:12px}
.rd .conf .ln{display:flex;justify-content:space-between;font-size:.85rem;color:var(--muted);margin-bottom:4px}
.rd .conf .ln b{color:var(--text)}
.rd .pics{display:flex;gap:10px;align-items:flex-start}
.rd figure{margin:0;text-align:center;font-size:.75rem;color:var(--muted)}
.rd figure .pic,.rd .tile .pic{width:104px;height:104px;border-radius:14px;background:var(--surface2);border:1px solid var(--line);display:flex;align-items:center;justify-content:center;overflow:hidden;font-size:3rem}
.rd figure img,.rd .tile .pic img{width:100%;height:100%;object-fit:contain;max-width:240px}
.rd .bar{flex:1;height:9px;border-radius:99px;background:var(--surface2);overflow:hidden;border:1px solid var(--line)}
.rd .bar i{display:block;height:100%;background:var(--bar);border-radius:99px;transform-origin:right center;animation:grow .7s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--i,0)*70ms)}
.rd .top1 .bar i,.rd .you .bar i,.rd .bar.hi i{background:var(--accent)}
.rd .row{display:flex;align-items:center;gap:12px;padding:10px 14px;background:var(--surface);border:1px solid var(--line);border-radius:12px;margin-bottom:8px}
.rd .row .nm{flex:0 0 36%;font-weight:600;overflow-wrap:anywhere}
.rd .row .pct{flex:0 0 54px;text-align:left;font-weight:700}
.rd .row .badge{flex:0 0 auto;font-size:.72rem;font-weight:700;padding:1px 8px;border-radius:99px;background:var(--accent);color:#03213f}
.rd .note{color:var(--muted);font-size:.85rem;margin-top:6px}
.rd .sec{font-size:1rem;font-weight:700;margin:14px 0 8px}
.rd .chips{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center}
.rd .chip{padding:4px 12px;border-radius:99px;background:var(--surface2);border:1px solid var(--line);font-weight:600;font-size:.9rem}
.rd .plus{color:var(--muted);font-weight:700}

/* bundles */
.rd .bcard{background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:16px 18px;margin-bottom:12px;animation:rise .35s ease both;animation-delay:calc(var(--i,0)*70ms)}
.rd .bhead{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.rd .disc{flex:0 0 auto;background:var(--accent);color:#03213f;font-weight:800;border-radius:10px;padding:2px 12px;font-size:1.05rem}
.rd .price{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;margin-top:12px}
.rd .new{font-size:2.1rem;font-weight:800;line-height:1.1}
.rd .old{font-size:1rem;color:var(--muted);text-decoration:line-through}
.rd .save{display:inline-block;background:var(--okbg);color:var(--ok);font-weight:800;padding:3px 12px;border-radius:99px;font-size:1rem;margin-top:8px}
.rd .pair{display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;margin-bottom:4px}
.rd .tile{display:flex;flex-direction:column;align-items:center;gap:8px;min-width:104px}
.rd .hook{background:var(--surface);border:1px solid var(--line);border-top:4px solid #f0a500;border-radius:16px;padding:14px 18px;margin:0 0 12px;box-shadow:var(--shadow)}
.rd .hook .you{display:inline-block;background:#f0a500;color:#1a1200;padding:1px 12px;border-radius:99px;font-weight:700;font-size:.82rem;margin-bottom:6px}
.rd .hook .hd{font-size:1.1rem;font-weight:700}
.rd .hook .sb{color:var(--muted);margin-top:2px;font-size:.9rem}

/* category */
.rd .rank{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.rd .rank b{font-size:2.2rem;font-weight:800;line-height:1}
.js-plotly-plot .modebar-container{display:none}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

/* empty / error states */
.rd .empty{display:flex;gap:14px;align-items:flex-start;padding:16px 18px;border-radius:16px;margin:12px 0;background:var(--surface);border:1px solid var(--line)}
.rd .empty .ico{flex:0 0 38px;height:38px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:1.2rem;background:var(--surface2)}
.rd .empty .t{font-weight:700;font-size:1.05rem}
.rd .empty .b{color:var(--muted);font-size:.92rem;margin-top:2px}
.rd .empty.warn{background:var(--warnbg);border-color:var(--warn)}.rd .empty.warn .ico{background:var(--warn);color:#fff}
.rd .empty.err{background:var(--errbg);border-color:var(--err)}.rd .empty.err .ico{background:var(--err);color:#fff}

/* landing */
.rd .banner{border-radius:18px;overflow:hidden;box-shadow:var(--shadow);position:relative;margin-bottom:14px}
.rd .banner img{display:block;width:100%;height:auto}
.rd .steps{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.rd .steps div{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:12px 14px;font-size:.9rem}
.rd .steps b{display:block;font-size:1rem}

/* sidebar: always navy (matches the template) whatever the page theme */
section[data-testid="stSidebar"]{background:#031a3d var(--side) center/cover no-repeat}
section[data-testid="stSidebar"] :is(p,li,h1,h2,h3,span,label,summary){color:#eaf3ff}
section[data-testid="stSidebar"] button{color:#eaf3ff}
.rd.side{color:#eaf3ff}
.rd.side .brand{display:flex;align-items:center;gap:12px;padding-bottom:14px;border-bottom:1px solid rgba(255,255,255,.25);margin-bottom:14px}
.rd.side .brand b{display:block;font-size:1.05rem;letter-spacing:.02em}
.rd.side .brand small{color:#22d3ee}
.rd.side h4{font-size:1rem;margin:16px 0 6px;color:#22d3ee}
.rd.side p,.rd.side li{font-size:.9rem;color:#eaf3ff}
.rd.side ul{padding-inline-start:18px;margin:0}

@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@media (prefers-reduced-motion:reduce){.rd *{animation:none!important}}
@media (max-width:640px){
  [data-testid="stMainBlockContainer"],.block-container{padding:.8rem .75rem 2rem}
  .rd .ttl{font-size:1.3rem}.rd .hero .nm{font-size:1.4rem}
  .rd .row{flex-wrap:wrap}.rd .row .nm{flex:1 1 100%}.rd .row .bar{flex:1 1 60%}
  .rd .new{font-size:1.8rem}.rd .steps{grid-template-columns:1fr}
  .rd figure .pic,.rd .tile .pic{width:84px;height:84px}
}
"""


def build_css(theme=None, side_b64=''):
    side = f"--side:url(data:image/jpeg;base64,{side_b64});" if side_b64 else ''
    return '<style>' + font_css() + theme_vars(theme) + ':root{' + side + '}' + BASE_CSS + '</style>'


# -------------------------------------------------------------- builders ----
def wrap(body, cls=''):
    return f'<div class="rd {cls}">{body}</div>'


def ltr(text):
    return f'<bdi dir="ltr">{escape(str(text))}</bdi>'


def pct(x):
    return ltr(f'{x:.0%}')


def money(x):
    return f'{ltr(f"{x:,.0f}")} ج'


@lru_cache(maxsize=512)
def _thumb_b64(path, size):
    """Resize before base64 so a 1 MB product photo never ends up inside the page."""
    im = Image.open(path)
    im.thumbnail((size, size))
    buf = io.BytesIO()
    try:
        im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(buf, 'WEBP', quality=80)
        mime = 'webp'
    except Exception:
        im.convert('RGB').save(buf, 'JPEG', quality=82)
        mime = 'jpeg'
    return mime, base64.b64encode(buf.getvalue()).decode()


def pil_data_uri(img, size=240):
    im = img.copy()
    im.thumbnail((size, size))
    buf = io.BytesIO()
    im.convert('RGB').save(buf, 'JPEG', quality=80)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def pic(pid):
    p = catalog_image(pid)
    if not p:
        return emoji(pid)
    if p.startswith('http'):
        return f'<img src="{escape(p)}" alt="{escape(names[pid])}" loading="lazy" referrerpolicy="no-referrer">'
    try:
        mime, data = _thumb_b64(p, 280)
    except Exception:
        return emoji(pid)
    return f'<img src="data:image/{mime};base64,{data}" alt="{escape(names[pid])}" loading="lazy">'


def tile(pid, name):
    return f'<div class="tile"><div class="pic">{pic(pid)}</div><span class="chip">{ltr(name)}</span></div>'


def top_bar():
    return wrap('<div class="top"><div class="mark" aria-hidden="true"><i></i><i></i><i></i></div>'
                '<div><div class="ttl">RetailDeep Assistant</div><div class="sub">BFCAI Team · DEPI</div></div></div>')


def conf_label(c):
    return 'عالية' if c >= 0.8 else 'متوسطة' if c >= 0.6 else 'مقبولة'


def hero(pid, conf=None, match=None, shot_uri=None):
    meta = info(pid)
    lb = 'المنتج اللي اتعرفنا عليه' if conf is not None else 'المنتج المختار'
    if match == 'similar':
        lb = 'أقرب منتج في الكتالوج'
    conf_html = ''
    if conf is not None:
        w = max(0, min(100, round(conf * 100)))
        conf_html = (f'<div class="conf"><div class="ln"><span>نسبة التأكد ({conf_label(conf)})</span><b>{pct(conf)}</b></div>'
                     f'<div class="bar hi" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{w}" '
                     f'aria-label="نسبة التأكد {w}%"><i style="width:{w}%"></i></div></div>')
    shot = ''
    if shot_uri:
        shot = (f'<figure><div class="pic"><img src="{shot_uri}" alt="الصورة اللي رفعتها"></div>'
                f'<figcaption>صورتك</figcaption></figure>')
    body = (f'<div class="hero"><div class="main"><div class="lb">{lb}</div><div class="nm">{ltr(names[pid])}</div>'
            f'<div class="meta"><span class="tag">{ltr(meta["category"])}</span><span class="tag">السعر {money(meta["price"])}</span></div>'
            f'{conf_html}</div>'
            f'<div class="pics">{shot}<figure><div class="pic">{pic(pid)}</div><figcaption>في الكتالوج</figcaption></figure></div></div>')
    return wrap(body)


def cobuy(pid, sug):
    rows = ''
    for i, s in enumerate(sug):
        w = round(s['share'] * 100)
        cls = 'row top1' if i == 0 else 'row'
        tag = '<span class="badge">الأعلى</span>' if i == 0 else ''
        rows += (f'<div class="{cls}" style="--i:{i}"><div class="nm">{ltr(s["name"])}</div>'
                 f'<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{w}" '
                 f'aria-label="{escape(s["name"])}: {w}% من الفواتير"><i style="width:{w}%"></i></div>{tag}'
                 f'<div class="pct">{pct(s["share"])}</div></div>')
    return wrap(rows + f'<div class="note">النسبة من الفواتير اللي فيها {ltr(names[pid])} وكمان المنتج ده</div>')


def cobuy_empty(top_sellers):
    chips = '<span class="plus">·</span>'.join(f'<span class="chip">{ltr(n)}</span>' for n in top_sellers)
    return wrap('<div class="empty"><div class="ico" aria-hidden="true">؟</div><div><div class="t">مفيش منتج بيتشرى معاه بشكل واضح</div>'
                '<div class="b">الأكتر طلباً عندنا:</div></div></div>' f'<div class="chips">{chips}</div>')


def bundle_card(pid, b, i=0):
    chips = '<span class="plus">+</span>'.join(f'<span class="chip">{ltr(n)}</span>' for n in b['items'])
    saved = b['regular'] - b['offer']
    disc = ltr('-' + f"{b['discount']:.0%}")
    return wrap(
        f'<div class="bcard" style="--i:{i}"><div class="bhead"><div class="chips">{chips}</div>'
        f'<span class="disc" aria-label="خصم {b["discount"]:.0%}">{disc}</span></div>'
        f'<div class="price"><span class="new">{money(b["offer"])}</span><span class="old">{money(b["regular"])}</span></div>'
        f'<div class="save">وفّر {money(saved)}</div>'
        f'<div class="note">بيتشتروا مع بعض في {pct(b["share"])} من فواتير {ltr(names[pid])}</div></div>')


def bundles_note():
    return wrap('<div class="note">السعر بعد الخصم تقدير مبني على متوسط الخصم اللي اتعمل فعلاً على المنتجات دي</div>')


def hook_intro(pid):
    return wrap('<div class="hook"><span class="you">خاص بيك إنت</span>'
                f'<div class="hd">اختار منتج واحد من دول وخده بخصم مع {ltr(names[pid])}</div>'
                '<div class="sb">العرض شغال طول ما المنتجين في نفس الطلب</div></div>')


def hook_card(pid, x):
    base = info(pid)['price']
    saved = x['price'] - x['offer']
    disc = ltr('-' + f"{x['discount']:.0%}")
    return wrap(
        f'<div class="bcard"><div class="bhead"><div class="pair">{tile(pid, names[pid])}<span class="plus">+</span>{tile(x["id"], x["name"])}</div>'
        f'<span class="disc">{disc}</span></div>'
        f'<div class="price"><span class="new">{money(base + x["offer"])}</span><span class="old">{money(base + x["price"])}</span></div>'
        f'<div class="save">وفّر {money(saved)}</div>'
        f'<div class="note">الخصم على {ltr(x["name"])} لما تاخده مع {ltr(names[pid])}</div></div>')


def no_bundle():
    return wrap('<div class="empty"><div class="ico" aria-hidden="true">؟</div><div><div class="t">مفيش باقة واضحة للمنتج ده</div></div></div>')


def category_summary(cv):
    return wrap(f'<div class="card"><div class="rank"><b>{ltr(cv["rank"])}</b><span>من {ltr(cv["total"])} منتج في {ltr(cv["category"])} (حسب الأكتر طلباً)</span></div></div>')


def alts_rows(alts):
    if not alts:
        return ''
    rows = ''.join(f'<div class="row"><div class="nm">{ltr(x["name"])}</div><div class="pct" style="flex:0 0 auto">{money(x["price"])}</div></div>' for x in alts)
    return wrap('<div class="sec">بدائل في نفس الفئة</div>' + rows)


def rank_data(pid, top=6):
    """Read-only view of the same numbers category_view() ranks by (Lines)."""
    cat = catalog.loc[pid, 'Category']
    ids = [p for p in catalog[catalog['Category'] == cat].index if p not in HIDDEN]
    ranked = sorted(ids, key=lambda p: -float(off.loc[p, 'Lines']))
    shown = ranked[:top]
    if pid not in shown:
        shown = shown[:-1] + [pid]
    return [(catalog.loc[p, 'Product'], int(off.loc[p, 'Lines']), p == pid) for p in shown]


def rank_summary_text(pid):
    d = rank_data(pid)
    return 'ترتيب الأكتر طلباً في الفئة: ' + '، '.join(f'{n} {v:,}' + (' (المنتج الحالي)' if cur else '') for n, v, cur in d)


def rank_figure(pid, theme=None):
    """Horizontal Plotly bars; the selected product uses the accent colour."""
    if go is None:
        return None
    t = DARK if theme == 'dark' else LIGHT
    txt = t['text'] if theme in ('dark', 'light') else '#8aa0bd'
    d = rank_data(pid)
    fig = go.Figure(go.Bar(
        x=[v for _, v, _ in d], y=[n for n, _, _ in d], orientation='h',
        marker_color=[t['accent'] if cur else t['bar'] for _, _, cur in d],
        text=[f'{v:,}' for _, v, _ in d], textposition='outside', cliponaxis=False,
        hovertemplate='%{y}: %{x:,} مرة بيع<extra></extra>'))
    fig.update_layout(
        height=44 * len(d) + 30, margin=dict(l=10, r=10, t=6, b=6), bargap=.35, showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Cairo, 'Segoe UI', Tahoma, sans-serif", color=txt, size=13),
        xaxis=dict(visible=False, autorange='reversed'),
        yaxis=dict(autorange='reversed', side='right', showgrid=False, ticksuffix='  '))
    return fig


def rank_fallback_bars(pid):
    d = rank_data(pid)
    mx = max(v for _, v, _ in d) or 1
    rows = ''.join(
        f'<div class="row{" you" if cur else ""}" style="--i:{i}"><div class="nm">{ltr(n)}</div>'
        f'<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="{mx}" aria-valuenow="{v}" aria-label="{escape(n)}: {v:,}">'
        f'<i style="width:{v / mx * 100:.0f}%"></i></div><div class="pct">{ltr(f"{v:,}")}</div></div>' for i, (n, v, cur) in enumerate(d))
    return wrap(rows)


def empty_state(kind, title, body):
    ico = {'none': '؟', 'nomatch': '؟', 'unsure': '!', 'err': '!'}.get(kind, '!')
    cls = 'err' if kind == 'err' else 'warn'
    return wrap(f'<div class="empty {cls}" role="status"><div class="ico" aria-hidden="true">{ico}</div>'
                f'<div><div class="t">{title}</div><div class="b">{body}</div></div></div>')


def welcome(home_b64=''):
    img = (f'<div class="banner"><img src="data:image/jpeg;base64,{home_b64}" alt="BFCAI Team — DEPI Final Project" loading="lazy"></div>'
           if home_b64 else '')
    steps = ('<div class="steps"><div><b>اختار</b>من القايمة من غير كاميرا</div>'
             '<div><b>صوّر</b>وجّه الكاميرا على المنتج</div><div><b>ارفع</b>صورة جاهزة للمنتج</div></div>')
    return wrap(img + '<div class="sec">ابدأ بمنتج وهتلاقي هنا بيشتروا معاه إيه والباقات المتاحة</div>' + steps)


def sidebar_html():
    team = ['شريف أيمن السيد عزب', 'سما داود محمد المشوخي', 'علي محمد حسن محمد', 'منة مجدي حسن احمد', 'روان باسم محمد عبدالستار']
    li = ''.join(f'<li>{escape(n)}</li>' for n in team)
    return wrap(
        '<div class="brand"><div class="mark" aria-hidden="true"><i></i><i></i><i></i></div>'
        '<div><b>BFCAI TEAM</b><small>Depi final project</small></div></div>'
        '<h4>عن المشروع</h4><p>RetailDeep Assistant هو الجزء التفاعلي في مشروع التخرج Retail Intelligence &amp; Market Basket Analysis Platform. '
        'بيعرض للمستخدم المنتجات اللي بتتشرى مع بعض والباقات المقترحة، سواء اختار المنتج أو صوّره.</p>'
        f'<h4>فريق BFCAI</h4><ul>{li}</ul>', 'side')


@lru_cache(maxsize=4)
def asset_b64(name):
    p = os.path.join(HERE, 'assets', name)
    return base64.b64encode(open(p, 'rb').read()).decode() if os.path.exists(p) else ''
