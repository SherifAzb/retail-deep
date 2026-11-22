# تحسينات الـ UI/UX (RetailDeep)

المنطق (الـ key، الـ Gemini client، `identify`، `decide`، الداتا) زي ما هو. اللي اتغير: `app.py` (الـ layout) + `ui.py` (CSS وHTML) + ملفات مساعدة.

## تشغيل وتجربة
```bash
pip install -r requirements.txt
streamlit run app.py
```
جرّب: Chrome DevTools ← Toggle device toolbar (عرض 390px)، وبدّل الـ theme من Settings ← Theme (Light / Dark).
معاينة بدون Streamlit (HTML/CSS بس): `python preview_ui.py` وافتح `preview_*.html`.

## Commits مقترحة (واحد لكل سطر)
1. `ui: split CSS/HTML builders into ui.py` — فصل الشكل عن اللوجيك.
2. `ui: RTL on whole app, widgets, dropdowns, toasts` — اتجاه RTL للـ selectbox/radio/uploader/camera مع bdi للأرقام.
3. `ui: theme tokens (light/dark) from BFCAI palette` — ألوان من الصور، وشيل `color:#000`.
4. `ui: wide layout, two columns, stacked on mobile` — المنتج يمين، التوصيات شمال.
5. `ui: hero first, single small thumbnail` — الاسم + نسبة التأكد الأول، والصورة مرة واحدة صغيرة.
6. `ux: st.status steps + retry + friendly errors` — خطوات، زر "جرّب تاني"، والتفاصيل الفنية في expander.
7. `ux: empty states + manual product picker` — توضيح + زر اختيار يدوي.
8. `ui: tabs (بيشتروا معاه / الباقات / الفئة)`.
9. `ui: bundle cards with discount badge, big new price, وفّر X ج`.
10. `ui: highlighted bars, aria-labels, Plotly category rank (HTML fallback)`.
11. `polish: toast, collapsed sidebar, resized base64 images, font fallback`.

## الخط (Cairo) بدون Google
حمّل `Cairo` (variable, woff2) وحطه في `static/fonts/Cairo.woff2`؛ التطبيق بيستخدمه تلقائيًا (و`enableStaticServing` متفعّل في `.streamlit/config.toml`). لو الملف مش موجود بيرجع لـ Google Fonts ثم خطوط النظام.
