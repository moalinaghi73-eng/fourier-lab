# آزمایشگاه تعاملی سری فوریه

## اجرا در macOS
1. Python 3.10 یا جدیدتر نصب باشد.
2. Terminal را در پوشه پروژه باز کن.
3. محیط مجازی بساز:
   `python3 -m venv .venv`
4. فعالش کن:
   `source .venv/bin/activate`
5. کتابخانه‌ها را نصب کن:
   `python -m pip install -r requirements.txt`
6. برنامه را اجرا کن:
   `python -m streamlit run app.py`

برنامه معمولاً در نشانی `http://localhost:8501` باز می‌شود.

## اجرا در Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## توابع قابل استفاده
`x`, `x**2`, `sin(x)`, `cos(2*x)`, `exp(-x**2)`, `abs(x)`,
`sign(sin(x))`, `sin(x) + 0.35*cos(3*x)`

برای توان از `**` استفاده کن. توابع آماده نیز از منوی سمت راست قابل انتخاب‌اند.

## امکانات
- مقایسه تابع اصلی و مجموع جزئی سری فوریه
- تغییر تعداد هارمونیک‌ها
- نمایش جداگانه هارمونیک‌ها
- انتخاب و بررسی یک هارمونیک
- نمودار خطای نقطه‌ای و RMSE
- طیف دامنه و جدول ضرایب
- توضیحات و فرمول‌های ریاضی
