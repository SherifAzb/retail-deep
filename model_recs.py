"""Menna's deep recommender as a tab in RetailDeep.

The model (deepM/recommender.keras + Menna_Recommender_Fixed.ipynb in the analysis repo)
scores every product for every customer and keeps the top 10 for next month. Its output
lives in model_recs_data.zip next to this file:

    recommendations.csv   Customer_ID, Rank, Product_ID          (6993 customers x 10)
    customer_profiles.csv one row per customer: segment + basics

Nothing here touches the existing product tabs: the data is loaded lazily, and any
problem shows a friendly message inside this tab instead of breaking the app.
"""
import io
import os
import zipfile

import pandas as pd
import streamlit as st

import ui
from recommend import catalog, names

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_ZIP = os.path.join(HERE, 'model_recs_data.zip')
DATA_DIR = HERE

# segment names come from the analysis repo (ML/Final (1).ipynb, KMeans k=3)
SEGMENTS = {
    'Champions': ('أبطال', '#12803a'),
    'Potential Loyalists': ('ولاء محتمل', '#0e7490'),
    'At Risk Customers': ('معرّضين للفقد', '#b45309'),
}
GENDERS = {'Male': 'ذكر', 'Female': 'أنثى'}

CSS = """<style>
.rd .mgrid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:6px}
.rd .mcard{direction:rtl;display:flex;align-items:center;gap:12px;background:var(--glass);backdrop-filter:blur(12px);
  border:1px solid var(--line);border-radius:16px;padding:10px 12px;box-shadow:var(--shadow);
  animation:rise .4s ease backwards;animation-delay:calc(var(--i,0)*45ms)}
.rd .mcard .rk{flex:0 0 30px;height:30px;border-radius:10px;background:var(--surface2);border:1px solid var(--line);
  display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.9rem}
.rd .mcard.top .rk{background:var(--accent);color:#03213f;border-color:transparent}
.rd .mcard .ph{flex:0 0 62px;width:62px;height:62px;border-radius:12px;background:#fff;border:1px solid var(--line);
  display:flex;align-items:center;justify-content:center;overflow:hidden;font-size:1.8rem}
.rd .mcard .ph img{width:100%;height:100%;object-fit:contain}
.rd .mcard .tx{min-width:0}
.rd .mcard .nm{font-weight:700;font-size:.95rem;line-height:1.35;overflow-wrap:anywhere}
.rd .mcard .ct{color:var(--muted);font-size:.8rem;margin-top:2px}
.rd .who{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px}
.rd .who .id{font-size:1.5rem;font-weight:800}
.rd .seg i{width:9px;height:9px;border-radius:50%;background:var(--muted);display:inline-block}
.rd .seg{display:inline-flex;align-items:center;gap:6px;padding:4px 14px;border-radius:99px;
  background:var(--surface2);border:1px solid var(--line);font-weight:700;font-size:.95rem}
@media (pointer:coarse),(max-width:700px){
  .rd .mgrid{grid-template-columns:1fr}
  .rd .mcard{background:var(--surface);backdrop-filter:none;animation:none}
  .rd .mcard .ph{flex:0 0 54px;width:54px;height:54px}
}
</style>"""


@st.cache_data(show_spinner=False)
def load():
    """(recs_by_customer, profiles_by_customer, labels). Raises if the data is missing."""
    if os.path.exists(DATA_ZIP):
        with zipfile.ZipFile(DATA_ZIP) as z:
            recs = pd.read_csv(io.BytesIO(z.read('recommendations.csv')))
            prof = pd.read_csv(io.BytesIO(z.read('customer_profiles.csv')))
    else:
        recs = pd.read_csv(os.path.join(DATA_DIR, 'recommendations.csv'))
        prof = pd.read_csv(os.path.join(DATA_DIR, 'customer_profiles.csv'))

    need_recs = {'Customer_ID', 'Rank', 'Product_ID'}
    need_prof = {'Customer_ID', 'Segment', 'Invoices', 'Spend', 'Last_Purchase'}
    if not need_recs.issubset(recs.columns) or not need_prof.issubset(prof.columns):
        raise ValueError('unexpected columns')

    recs = recs.sort_values(['Customer_ID', 'Rank'])
    by_customer = {cid: g['Product_ID'].tolist() for cid, g in recs.groupby('Customer_ID', sort=False)}
    profiles = prof.set_index('Customer_ID')
    labels = {}
    for cid, row in profiles.iterrows():
        seg_ar = SEGMENTS.get(row['Segment'], (row['Segment'], ''))[0]
        labels[cid] = f"{cid} · {seg_ar} · {int(row['Invoices'])} فاتورة"
    return by_customer, profiles, labels


def _tag(text):
    return f'<span class="tag">{text}</span>'


def customer_card(cid, row):
    seg_en = row.get('Segment')
    seg_ar, dot = SEGMENTS.get(seg_en, (str(seg_en), 'var(--muted)'))
    tags = [_tag(ui.ltr(seg_en))] if isinstance(seg_en, str) else []
    for value, mapping in ((row.get('Age_Group'), None), (row.get('Gender'), GENDERS), (row.get('City'), None)):
        if isinstance(value, str) and value:
            tags.append(_tag(mapping.get(value, value) if mapping else ui.ltr(value)))
    if isinstance(row.get('Loyalty'), str) and row['Loyalty']:
        tags.append(_tag('عضو ولاء' if row['Loyalty'].lower().startswith('y') else 'مش عضو ولاء'))
    if isinstance(row.get('Fav_Category'), str) and row['Fav_Category']:
        tags.append(_tag('أكتر فئة ' + ui.ltr(row['Fav_Category'])))

    spend = float(row['Spend'])
    avg = float(row['Avg_Invoice']) if 'Avg_Invoice' in row and pd.notna(row.get('Avg_Invoice')) else spend / max(1, int(row['Invoices']))
    kpis = ''.join([
        f'<div class="kpi" style="--i:0"><div class="k">{ui.ltr("عدد الفواتير")}</div>'
        f'<div class="v">{ui.ltr(int(row["Invoices"]))}</div><div class="s">فاتورة خلال 2024 و2025</div></div>',
        f'<div class="kpi" style="--i:1"><div class="k">إجمالي المشتريات</div>'
        f'<div class="v">{ui.money(spend)}</div><div class="s">متوسط الفاتورة {ui.money(avg)}</div></div>',
        f'<div class="kpi" style="--i:2"><div class="k">آخر شراء</div>'
        f'<div class="v">{ui.ltr(str(row["Last_Purchase"]))}</div><div class="s">آخر مرة اشترى فيها</div></div>',
    ])
    return ui.wrap(
        f'<div class="card"><div class="who"><span class="id">{ui.ltr(cid)}</span>'
        f'<span class="seg"><i style="background:{dot}"></i>{seg_ar}</span></div>'
        f'<div class="meta" style="margin-top:10px">{"".join(tags)}</div></div>'
        f'<div class="kpis">{kpis}</div>')


def product_card(rank, pid, i):
    name = names.get(pid, pid)
    try:
        cat = catalog.loc[pid, 'Category']
        price = float(catalog.loc[pid, 'Price'])
        price_txt = ui.money(price)
    except Exception:
        cat, price_txt = '—', ''
    return (f'<div class="mcard{" top" if rank == 1 else ""}" style="--i:{i}">'
            f'<div class="rk">{ui.ltr(rank)}</div>'
            f'<div class="ph">{ui.pic(pid, 200)}</div>'
            f'<div class="tx"><div class="nm">{ui.ltr(name)}</div>'
            f'<div class="ct">{ui.ltr(cat)} · {price_txt}</div></div></div>')


def render():
    """The whole tab. Never raises: a missing file or bad row shows a message here only."""
    st.markdown(CSS, unsafe_allow_html=True)
    try:
        by_customer, profiles, labels = load()
    except Exception:
        st.markdown(ui.coach('🧠', 'توصية الموديل', 'الموديل بيرشّح ١٠ منتجات لكل عميل للشهر الجاي بناءً على مشترياته السابقة.'), unsafe_allow_html=True)
        st.markdown(ui.empty_state('err', 'بيانات التوصيات مش موجودة على السيرفر',
                                   'لازم ملف model_recs_data.zip (فيه recommendations.csv وcustomer_profiles.csv) يتحط جنب app.py.'), unsafe_allow_html=True)
        return

    st.markdown(ui.coach('🧠', 'توصية الموديل',
                         'موديل التوصية بيتوقّع أعلى ١٠ منتجات لكل عميل للشهر الجاي من تاريخ مشترياته. '
                         'اختار عميل وشوف توصيته.'), unsafe_allow_html=True)

    ids = sorted(labels)
    c1, c2 = st.columns([1, 2], gap='medium')
    with c1:
        q = st.text_input('ابحث بكود العميل', placeholder='C00112', key='rdm_q')
    q = (q or '').strip().upper()
    if q:
        shown = [i for i in ids if q in i][:200]
    else:
        step = max(1, len(ids) // 24)
        shown = ids[::step][:24]
    with c2:
        if not shown:
            st.markdown(ui.wrap('<div class="note">مفيش عميل بالكود ده. جرّب C00 وبعدها رقم.</div>'), unsafe_allow_html=True)
            return
        pick = st.selectbox('العميل', shown, index=None, key='rdm_pick', format_func=lambda i: labels[i],
                            placeholder='اختار العميل من القايمة (تقدر تكتب للبحث)')
    if not pick:
        st.caption('في ٦٩٩٣ عميل عندهم توصية من الموديل. اكتب كود العميل فوق عشان تلاقيه، أو اختار واحد من القايمة.')
        return

    row = profiles.loc[pick]
    st.markdown(customer_card(pick, row), unsafe_allow_html=True)

    pids = by_customer.get(pick, [])
    st.markdown(ui.section_head('🧠', 'توصيات الشهر الجاي', 'أعلى ١٠ منتجات متوقعة للعميل ده، بالترتيب'), unsafe_allow_html=True)
    if not pids:
        st.markdown(ui.empty_state('none', 'مفيش توصية للعميل ده', 'الموديل مش مطّلع توصيات للعميل ده.'), unsafe_allow_html=True)
        return
    cards = ''.join(product_card(i + 1, pid, i) for i, pid in enumerate(pids))
    st.markdown(ui.wrap(f'<div class="mgrid">{cards}</div>'
                        '<div class="note">توصية الموديل الشهر الجاي بناءً على مشترياته السابقة.</div>'),
                unsafe_allow_html=True)
