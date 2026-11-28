# النشر (Deployment)

المفتاح بس هو `GEMINI_API_KEY`. مفيش حاجة تانية مطلوبة.

## 1) Streamlit Community Cloud (الأسهل)
1. ارفع المشروع على GitHub (من غير `gemini_key.txt`، وهو متحط في `.gitignore`).
2. share.streamlit.io ← New app ← اختار الريبو و`app.py`.
3. App settings ← Secrets ← حط:
   ```toml
   GEMINI_API_KEY = "your-key"
   ```
4. اختياري: متغيرات الحدود (تحت).

## 2) Docker (Render / Railway / Cloud Run / VPS)
```bash
docker build -t retail-deep .
docker run -p 8501:8501 -e GEMINI_API_KEY=your-key retail-deep
```
الصورة بتقرا `PORT` من البيئة (Cloud Run وRender بيحطوه تلقائياً)، وفيها healthcheck على `/_stcore/health`.

## الحدود اللي بتحمي المفتاح (`limits.py`)
كل طلب Gemini (رسالة شات، تفريغ صوت، تعرّف على صورة) بيتحسب. الحدود في الذاكرة لكل نسخة من السيرفر:

| متغير | الافتراضي | معناه |
|:--|:--|:--|
| `RD_GLOBAL_PER_MIN` | 30 | أقصى طلبات في الدقيقة لكل المستخدمين |
| `RD_DAILY_CAP` | 2000 | أقصى طلبات في اليوم |
| `RD_CLIENT_PER_HOUR` | 40 | أقصى طلبات لكل زائر في الساعة (بالـ IP لو متاح) |

كمان: 40 رسالة للجلسة و800 حرف للرسالة (`chat_ui.py`) وحد رفع الصور 8MB (`.streamlit/config.toml`).
لو شغّلت أكتر من نسخة من السيرفر، كل نسخة ليها عدّادها. ولو الـ quota في حساب Gemini نفسه صغير حط الأرقام أقل.

## متغيرات تانية
- `RD_CHAT_MODELS="model-a,model-b"` موديلات الشات (الأول أساسي والتاني احتياطي).

## الخط (اختياري)
`python scripts/get_font.py` بينزّل Cairo في `static/fonts/` فالتطبيق مبيعتمدش على Google Fonts. من غيره بيشتغل عادي.

## اختبارات
```bash
python -m unittest discover -s tests
```
