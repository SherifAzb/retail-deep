"""Static preview of the UI (no Streamlit needed): python preview_ui.py -> preview_*.html"""
import sys
from PIL import Image
import ui
from recommend import suggestions, bundles, hook, category_view, top_sellers, names, image as cimg

def page(theme, parts_prod, parts_rec, sidebar=True):
    css = ui.build_css(theme, ui.asset_b64('side.jpg'))
    tpl = f'''<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{css}
<style>body{{margin:0}}.stApp{{min-height:100vh}}.wrap{{direction:rtl;max-width:1240px;margin:0 auto;padding:1.4rem 1.6rem}}
.cols{{display:flex;gap:2rem}}.cols>div:first-child{{flex:5}}.cols>div:last-child{{flex:7}}
@media(max-width:640px){{.wrap{{padding:.8rem .75rem}}.cols{{flex-direction:column;gap:1rem}}}}</style></head>
<body><div class="stApp"><div class="wrap">{ui.top_bar()}<div class="cols"><div>{parts_prod}</div><div>{parts_rec}</div></div></div></div></body></html>'''
    return tpl

def result_parts(pid, conf=0.93, match='exact'):
    shot = ui.pil_data_uri(Image.open(cimg(pid)).convert('RGB')) if cimg(pid) else None
    prod = ui.hero(pid, conf, match, shot)
    sug = suggestions(pid)
    rec = '<h3 style="margin:0 0 8px">بيشتروا معاه</h3>' + (ui.cobuy(pid, sug) if sug else ui.cobuy_empty(top_sellers))
    bnd = bundles(pid)
    rec += '<h3>الباقات</h3>'
    if bnd:
        rec += ''.join(ui.bundle_card(pid, b, i) for i, b in enumerate(bnd)) + ui.bundles_note()
    else:
        h = hook(pid)
        rec += ui.hook_intro(pid) + (ui.hook_card(pid, h[0]) if h else ui.no_bundle())
    cv = category_view(pid)
    rec += '<h3>الفئة</h3>' + ui.category_summary(cv) + ui.rank_fallback_bars(pid) + ui.alts_rows(cv['alts'])
    return prod, rec

if __name__ == '__main__':
    for theme in ('light', 'dark'):
        open(f'preview_landing_{theme}.html','w').write(page(theme, ui.empty_state('unsure','الصورة مش واضحة كفاية','جرّب تصوّر المنتج من قرب وإضاءة أحسن، أو اختاره بنفسك.'), ui.welcome(ui.asset_b64('home.jpg'))))
        for pid in ('P001', 'P010'):
            pr, rc = result_parts(pid)
            open(f'preview_{pid}_{theme}.html','w').write(page(theme, pr, rc))
    print('ok')
