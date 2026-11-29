import streamlit as st
import numpy as np
import sympy as sp
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.integrate import quad

st.set_page_config(page_title="آزمایشگاه تعاملی سری فوریه", page_icon="〰️", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
h1, h2, h3 {letter-spacing: -0.3px;}
[data-testid="stMetric"] {background: rgba(120,120,120,.07); padding: 12px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.title("〰️ آزمایشگاه تعاملی سری فوریه")
st.caption("Fourier Series Explorer | مشاهده مؤلفه‌ها، طیف هارمونیک‌ها و همگرایی مجموع جزئی")

PRESETS = {
    "موج مربعی": ("sign(sin(x))", -np.pi, np.pi),
    "موج مثلثی": ("(2/pi)*asin(sin(x))", -np.pi, np.pi),
    "موج دندانه‌اره‌ای": ("x", -np.pi, np.pi),
    "قدر مطلق سینوس": ("abs(sin(x))", -np.pi, np.pi),
    "تابع x²": ("x**2", -np.pi, np.pi),
    "سینوس ساده": ("sin(x)", -np.pi, np.pi),
    "ترکیب چند موج": ("sin(x) + 0.35*cos(3*x)", -np.pi, np.pi),
    "تابع نمایی": ("exp(-x**2)", -2.5, 2.5),
}

with st.sidebar:
    st.header("تنظیمات تابع")
    preset = st.selectbox("تابع آماده", ["تابع دلخواه"] + list(PRESETS))
    if preset == "تابع دلخواه":
        default_expr, default_a, default_b = "x", -np.pi, np.pi
    else:
        default_expr, default_a, default_b = PRESETS[preset]
    expr_text = st.text_input("تابع f(x)", value=default_expr,
                              help="نمونه‌ها: x**2 ، sin(x) ، exp(-x**2) ، abs(x)")
    a = st.number_input("ابتدای بازه a", value=float(default_a), format="%.4f")
    b = st.number_input("انتهای بازه b", value=float(default_b), format="%.4f")
    N = st.slider("تعداد هارمونیک‌ها N", 1, 60, 10)
    show_components = st.checkbox("نمایش جداگانه هارمونیک‌ها", value=True)
    show_partial = st.checkbox("نمایش مجموع جزئی سری فوریه", value=True)
    show_original = st.checkbox("نمایش تابع اصلی", value=True)
    st.divider()
    st.caption("نکته: تابع روی بازه انتخابی تعریف و سپس به‌صورت تناوبی تکرار می‌شود.")

if b <= a:
    st.error("انتهای بازه باید از ابتدای آن بزرگ‌تر باشد.")
    st.stop()

x = sp.symbols("x", real=True)
allowed = {
    "x": x, "pi": sp.pi, "E": sp.E,
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "exp": sp.exp, "sqrt": sp.sqrt, "log": sp.log,
    "Abs": sp.Abs, "abs": sp.Abs, "sign": sp.sign
}

try:
    expr = sp.sympify(expr_text, locals=allowed)
    if expr.free_symbols - {x}:
        raise ValueError("فقط متغیر x مجاز است.")
    f = sp.lambdify(x, expr, modules=["numpy"])
    def eval_f(z):
        out = np.asarray(f(z), dtype=float)
        if out.shape == ():
            out = np.full_like(np.asarray(z, dtype=float), float(out), dtype=float)
        return out
    test = eval_f(np.linspace(a, b, 500))
    if not np.all(np.isfinite(test)):
        raise ValueError("تابع در بخشی از بازه مقدار نامتناهی یا تعریف‌نشده دارد.")
except Exception as e:
    st.error(f"خواندن تابع با مشکل روبه‌رو شد: {e}")
    st.info("از عملگر ** برای توان استفاده کن. مثال: sin(x) + 0.5*cos(2*x)")
    st.stop()

T = b - a
w0 = 2*np.pi/T

def scalar_f(z):
    val = f(z)
    return float(np.asarray(val))

try:
    # Fourier coefficients on [a,b]
    a0 = 2/T * quad(scalar_f, a, b, limit=500)[0]
    an = np.zeros(N+1)
    bn = np.zeros(N+1)
    for n in range(1, N+1):
        an[n] = 2/T * quad(lambda z: scalar_f(z)*np.cos(n*w0*(z-a)), a, b, limit=500)[0]
        bn[n] = 2/T * quad(lambda z: scalar_f(z)*np.sin(n*w0*(z-a)), a, b, limit=500)[0]
except Exception as e:
    st.error(f"محاسبه انتگرال‌ها ناموفق بود: {e}")
    st.stop()

xx = np.linspace(a, b, 1800)
yy = eval_f(xx)
components = []
partial = np.full_like(xx, a0/2, dtype=float)
for n in range(1, N+1):
    component = an[n]*np.cos(n*w0*(xx-a)) + bn[n]*np.sin(n*w0*(xx-a))
    components.append(component)
    partial += component

rmse = float(np.sqrt(np.mean((yy-partial)**2)))
amp = np.sqrt(an[1:]**2 + bn[1:]**2)

m1, m2, m3, m4 = st.columns(4)
m1.metric("تعداد هارمونیک", N)
m2.metric("دوره تناوب T", f"{T:.4g}")
m3.metric("خطای RMSE", f"{rmse:.5g}")
m4.metric("فرکانس پایه ω₀", f"{w0:.4g}")

tab1, tab2, tab3, tab4 = st.tabs(["نمودار و همگرایی", "هارمونیک‌ها", "طیف و ضرایب", "راهنمای ریاضی"])

with tab1:
    fig = go.Figure()
    if show_original:
        fig.add_trace(go.Scatter(x=xx, y=yy, mode="lines", name="تابع اصلی f(x)",
                                 line=dict(width=3, color="#222222")))
    if show_partial:
        fig.add_trace(go.Scatter(x=xx, y=partial, mode="lines", name=f"مجموع جزئی S{N}(x)",
                                 line=dict(width=3, dash="dash", color="#e4572e")))
    fig.update_layout(title="مقایسه تابع اصلی و تقریب فوریه", xaxis_title="x",
                      yaxis_title="مقدار تابع", template="plotly_white",
                      hovermode="x unified", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("با تغییر N در نوار کناری، تعداد جمله‌های سری و میزان نزدیکی تقریب را تغییر بده.")

    if show_partial:
        err_fig = go.Figure()
        err_fig.add_trace(go.Scatter(x=xx, y=np.abs(yy-partial), mode="lines",
                                     name="|f(x) − Sₙ(x)|", line=dict(color="#7b2cbf", width=2)))
        err_fig.update_layout(title="خطای نقطه‌ای تقریب", xaxis_title="x",
                              yaxis_title="خطای مطلق", template="plotly_white")
        st.plotly_chart(err_fig, use_container_width=True)

with tab2:
    st.markdown("هر منحنی رنگی، سهم یک هارمونیک در ساخت مجموع نهایی است.")
    comp_fig = go.Figure()
    comp_fig.add_hline(y=0, line_width=1, line_color="gray")
    for n, comp in enumerate(components, start=1):
        comp_fig.add_trace(go.Scatter(x=xx, y=comp, mode="lines", name=f"هارمونیک {n}",
                                      line=dict(width=1.7)))
    comp_fig.add_trace(go.Scatter(x=xx, y=partial, mode="lines", name="مجموع همه مؤلفه‌ها",
                                  line=dict(width=3, color="#111111", dash="dash")))
    comp_fig.update_layout(title="مؤلفه‌های هارمونیکی و مجموع آن‌ها",
                           xaxis_title="x", yaxis_title="دامنه مؤلفه",
                           template="plotly_white", hovermode="x unified",
                           legend=dict(orientation="h"))
    st.plotly_chart(comp_fig, use_container_width=True)
    selected_n = st.slider("انتخاب هارمونیک برای بررسی", 1, N, 1, key="selected_harmonic")
    one = components[selected_n-1]
    one_fig = go.Figure()
    one_fig.add_trace(go.Scatter(x=xx, y=one, name=f"هارمونیک {selected_n}", line=dict(width=3)))
    one_fig.update_layout(title=f"نمایش هارمونیک شماره {selected_n}",
                          xaxis_title="x", yaxis_title="مقدار", template="plotly_white")
    st.plotly_chart(one_fig, use_container_width=True)
    st.latex(rf"H_{{{selected_n}}}(x)=a_{{{selected_n}}}\cos({selected_n}\\omega_0(x-a))+b_{{{selected_n}}}\sin({selected_n}\\omega_0(x-a))")
    st.write(f"a{selected_n} = {an[selected_n]:.8g}  |  b{selected_n} = {bn[selected_n]:.8g}  |  دامنه = {amp[selected_n-1]:.8g}")

with tab3:
    spectrum = go.Figure()
    spectrum.add_trace(go.Bar(x=np.arange(1, N+1), y=amp, name="دامنه هارمونیک"))
    spectrum.update_layout(title="طیف دامنه هارمونیک‌ها", xaxis_title="شماره هارمونیک n",
                           yaxis_title="Aₙ = √(aₙ² + bₙ²)", template="plotly_white")
    st.plotly_chart(spectrum, use_container_width=True)
    st.markdown("**جدول ضرایب فوریه**")
    rows = [{"n": n, "aₙ": an[n], "bₙ": bn[n],
             "دامنه Aₙ": amp[n-1]} for n in range(1, N+1)]
    st.dataframe(rows, use_container_width=True, hide_index=True)
    st.write(f"ضریب ثابت: a₀ = **{a0:.10g}**  (جمله ثابت سری برابر a₀/2 است)")

with tab4:
    st.markdown("### رابطه سری فوریه در بازه [a,b]")
    st.latex(r"S_N(x)=\\frac{a_0}{2}+\\sum_{n=1}^{N}\\left[a_n\\cos(n\\omega_0(x-a))+b_n\\sin(n\\omega_0(x-a))\\right]")
    st.latex(r"\\omega_0=\\frac{2\\pi}{T},\\qquad T=b-a")
    st.markdown("### ضرایب فوریه")
    st.latex(r"a_0=\\frac{2}{T}\\int_a^b f(x)\\,dx")
    st.latex(r"a_n=\\frac{2}{T}\\int_a^b f(x)\\cos(n\\omega_0(x-a))\\,dx")
    st.latex(r"b_n=\\frac{2}{T}\\int_a^b f(x)\\sin(n\\omega_0(x-a))\\,dx")
    st.markdown("""
**برداشت مفهومی**
- هارمونیک اول، مؤلفه‌ای با فرکانس پایه ω₀ است.
- هارمونیک nام، فرکانس nω₀ دارد.
- مجموع جزئی Sₙ از جمله ثابت و n هارمونیک اول ساخته می‌شود.
- در نقاط پیوستگی، سری به مقدار تابع نزدیک می‌شود؛ در پرش‌ها معمولاً به میانگین حد چپ و راست همگرا می‌شود.
- نزدیک ناپیوستگی‌ها ممکن است نوسان و بیش‌جهش گیبس دیده شود.
""")
    st.warning("ضرایب با انتگرال‌گیری عددی محاسبه می‌شوند؛ برای توابع ناپیوسته، خطای عددی نزدیک نقاط پرش ممکن است کمی بیشتر باشد.")

st.divider()
st.caption("ساخته‌شده با Python • Streamlit • NumPy • SciPy • SymPy • Plotly")
