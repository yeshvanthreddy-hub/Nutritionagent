import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import google.generativeai as genai
import time
 
# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NutriAI — Personalised Nutrition Agent",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ── Premium CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@700&display=swap');
 
/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
}
 
/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
 
/* ── Hero section ── */
.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
}
.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #f9c846, #f97316, #e11d48);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.4rem;
}
.hero p {
    color: rgba(255,255,255,0.65);
    font-size: 1.1rem;
    font-weight: 300;
    margin-top: 0;
}
 
/* ── Glass card ── */
.glass-card {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 20px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}
.glass-card h3 {
    color: #f9c846;
    font-size: 1.1rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}
 
/* ── Metric chip ── */
.metric-row {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    justify-content: center;
    margin: 1.5rem 0;
}
.metric-chip {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 14px;
    padding: 1rem 1.6rem;
    text-align: center;
    min-width: 130px;
    flex: 1;
}
.metric-chip .label {
    color: rgba(255,255,255,0.5);
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.3rem;
}
.metric-chip .value {
    color: #fff;
    font-size: 1.6rem;
    font-weight: 700;
    line-height: 1;
}
.metric-chip .unit {
    color: rgba(255,255,255,0.45);
    font-size: 0.78rem;
    margin-top: 0.2rem;
}
 
/* ── BMI badge ── */
.bmi-badge {
    display: inline-block;
    padding: 0.35rem 1rem;
    border-radius: 50px;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.05em;
}
.bmi-underweight  { background:#3b82f620; color:#60a5fa; border:1px solid #3b82f640; }
.bmi-normal       { background:#22c55e20; color:#4ade80; border:1px solid #22c55e40; }
.bmi-overweight   { background:#f97316_20; color:#fb923c; border:1px solid #f9731640; }
.bmi-obese        { background:#ef444420; color:#f87171; border:1px solid #ef444440; }
 
/* ── Inputs ── */
div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] div {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 10px !important;
    color: white !important;
}
label { color: rgba(255,255,255,0.8) !important; font-size: 0.88rem !important; }
 
/* ── CTA button ── */
div[data-testid="stButton"] > button {
    width: 100%;
    padding: 0.85rem 2rem;
    background: linear-gradient(90deg, #f9c846, #f97316);
    color: #1a1a2e;
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    border: none;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.25s ease;
    box-shadow: 0 4px 20px rgba(249,115,22,0.4);
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(249,115,22,0.55);
}
 
/* ── Divider ── */
.fancy-divider {
    height: 2px;
    background: linear-gradient(90deg, transparent, #f9c84660, transparent);
    border: none;
    margin: 2rem 0;
}
 
/* ── Result area ── */
.result-box {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 16px;
    padding: 2rem 2.4rem;
    color: rgba(255,255,255,0.88);
    line-height: 1.8;
    font-size: 0.95rem;
}
.result-box h2, .result-box h3 {
    color: #f9c846;
}
.result-box strong {
    color: #f97316;
}
.result-box ul {
    padding-left: 1.4rem;
}
.result-box li {
    margin-bottom: 0.3rem;
}
 
/* ── Section label ── */
.section-tag {
    display: inline-block;
    background: linear-gradient(90deg,#f9c84620,#f9731620);
    border: 1px solid #f9c84640;
    color: #f9c846;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.9rem;
    border-radius: 50px;
    margin-bottom: 1rem;
}
 
/* ── Footer ── */
.footer {
    text-align:center;
    color: rgba(255,255,255,0.25);
    font-size: 0.78rem;
    padding: 2rem 0 1rem;
}
</style>
""", unsafe_allow_html=True)
 
# ── Gemini setup ──────────────────────────────────────────────────────────────
genai.configure(api_key='AIzaSyD1u4E2miSHHItqpLMhh_lzQGAGavy_SNI')
model = genai.GenerativeModel('gemini-3-flash-preview')
 
# ── Helper functions ──────────────────────────────────────────────────────────
def calculate_bmi(weight_kg, height_cm):
    h = height_cm / 100
    return round(weight_kg / (h ** 2), 1)
 
def bmi_category(bmi):
    if bmi < 18.5: return "Underweight", "bmi-underweight", "#60a5fa"
    elif bmi < 25:  return "Normal weight", "bmi-normal",      "#4ade80"
    elif bmi < 30:  return "Overweight",    "bmi-overweight",  "#fb923c"
    else:           return "Obese",         "bmi-obese",       "#f87171"
 
def calculate_bmr(weight_kg, height_cm, age, gender):
    if gender == "Male":
        return round(10 * weight_kg + 6.25 * height_cm - 5 * age + 5)
    return round(10 * weight_kg + 6.25 * height_cm - 5 * age - 161)
 
def tdee(bmr, activity):
    factors = {
        "Sedentary (little/no exercise)": 1.2,
        "Lightly active (1-3 days/week)": 1.375,
        "Moderately active (3-5 days/week)": 1.55,
        "Very active (6-7 days/week)": 1.725,
        "Extremely active (athlete)": 1.9,
    }
    return round(bmr * factors.get(activity, 1.2))
 
def build_prompt(age, height_cm, weight_kg, gender, bmi, category, bmr, tdee_val, activity, goal):
    return f"""
You are an expert certified nutritionist and dietitian. Analyse the user's health metrics
and provide a detailed, highly personalised nutrition plan. Format your response using
clean Markdown with the following sections:
 
## 🩺 Health Assessment
Interpret the BMI, BMR, body composition, and overall health. Be encouraging but honest.
 
## 🔥 Daily Caloric Needs
Show a table with:
| Goal | Daily Calories |
|------|---------------|
| Maintenance | ... |
| Weight Loss (0.5 kg/week) | ... |
| Weight Gain (0.5 kg/week) | ... |
 
## 🥩 Macronutrient Targets
Provide protein, carbohydrates, and fat in grams per day (based on their goal).
Show as a table.
 
## 📅 7-Day Personalised Meal Plan
For each day (Day 1 – Day 7), list:
- **Breakfast**
- **Mid-Morning Snack**
- **Lunch**
- **Evening Snack**
- **Dinner**
 
Tailor meals to the user's goal and BMI category. Include approximate calories per meal.
 
## ✅ Foods to Favour
Bullet list of 10 recommended foods with a brief reason for each.
 
## ❌ Foods to Limit / Avoid
Bullet list of 8 foods to reduce/avoid with a brief reason.
 
## 💧 Hydration & Lifestyle Tips
5 actionable tips on water intake, sleep quality, and light movement.
 
---
**User Profile:**
- Age: {age} years | Gender: {gender}
- Height: {height_cm} cm | Weight: {weight_kg} kg
- BMI: {bmi} ({category}) | BMR: {bmr} kcal/day
- Estimated TDEE: {tdee_val} kcal/day
- Activity Level: {activity}
- Primary Goal: {goal}
---
Be specific with meal names, portion sizes, and calorie counts. Use encouraging language.
""".strip()
 
# ── BMI Gauge chart ───────────────────────────────────────────────────────────
def bmi_gauge(bmi_val):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=bmi_val,
        number={"font": {"size": 36, "color": "white"}, "suffix": ""},
        gauge={
            "axis": {"range": [10, 40], "tickcolor": "rgba(255,255,255,0.4)",
                     "tickfont": {"color": "rgba(255,255,255,0.5)", "size": 11}},
            "bar": {"color": "#f97316", "thickness": 0.28},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [10, 18.5], "color": "rgba(96,165,250,0.25)"},
                {"range": [18.5, 25], "color": "rgba(74,222,128,0.25)"},
                {"range": [25, 30],  "color": "rgba(251,146,60,0.25)"},
                {"range": [30, 40],  "color": "rgba(248,113,113,0.25)"},
            ],
            "threshold": {"line": {"color": "#f9c846", "width": 3},
                          "thickness": 0.85, "value": bmi_val},
        },
        title={"text": "BMI Gauge", "font": {"color": "rgba(255,255,255,0.6)", "size": 13}},
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=40, b=10, l=20, r=20),
        height=220,
        font={"color": "white"},
    )
    return fig
 
# ── Macro donut chart ─────────────────────────────────────────────────────────
def macro_donut(protein_g, carb_g, fat_g):
    protein_cal = protein_g * 4
    carb_cal    = carb_g * 4
    fat_cal     = fat_g * 9
    fig = go.Figure(go.Pie(
        labels=["Protein", "Carbs", "Fat"],
        values=[protein_cal, carb_cal, fat_cal],
        hole=0.6,
        marker=dict(colors=["#f9c846", "#22c55e", "#f97316"],
                    line=dict(color="rgba(0,0,0,0.3)", width=2)),
        textfont=dict(color="white", size=12),
        hovertemplate="<b>%{label}</b><br>%{value} kcal (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text="Macros", x=0.5, y=0.5,
                       font=dict(size=14, color="rgba(255,255,255,0.6)"),
                       showarrow=False)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(font=dict(color="rgba(255,255,255,0.7)", size=11),
                    bgcolor="rgba(0,0,0,0)"),
        margin=dict(t=20, b=20, l=20, r=20),
        height=240,
    )
    return fig
 
# ── Caloric needs bar chart ───────────────────────────────────────────────────
def calorie_bar(maintenance, loss, gain):
    fig = go.Figure()
    categories = ["Weight Loss", "Maintenance", "Weight Gain"]
    values = [loss, maintenance, gain]
    colors = ["#60a5fa", "#4ade80", "#f97316"]
    fig.add_trace(go.Bar(
        x=categories, y=values,
        marker=dict(color=colors, line=dict(color="rgba(0,0,0,0.3)", width=1)),
        text=[f"{v:,} kcal" for v in values],
        textposition="outside",
        textfont=dict(color="white", size=11),
        hovertemplate="<b>%{x}</b><br>%{y:,} kcal/day<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(tickfont=dict(color="rgba(255,255,255,0.7)"),
                   showgrid=False, zeroline=False),
        yaxis=dict(tickfont=dict(color="rgba(255,255,255,0.5)"),
                   gridcolor="rgba(255,255,255,0.07)", zeroline=False),
        margin=dict(t=30, b=10, l=10, r=10),
        height=240,
        bargap=0.35,
    )
    return fig
 
# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN LAYOUT
# ═══════════════════════════════════════════════════════════════════════════════
 
# Hero
st.markdown("""
<div class="hero">
  <h1>🥗 NutriAI</h1>
  <p>Your AI-powered personal nutritionist — enter your details and get a science-backed diet plan in seconds.</p>
</div>
""", unsafe_allow_html=True)
 
# ── Input card ────────────────────────────────────────────────────────────────
st.markdown('<div class="glass-card"><h3>📋 Your Health Profile</h3>', unsafe_allow_html=True)
 
col1, col2, col3, col4 = st.columns(4)
with col1:
    age = st.number_input("Age (years)", min_value=10, max_value=100, value=25, step=1)
with col2:
    height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=170.0, step=0.5)
with col3:
    weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=70.0, step=0.5)
with col4:
    gender = st.selectbox("Gender", ["Male", "Female"])
 
col5, col6 = st.columns(2)
with col5:
    activity = st.selectbox("Activity Level", [
        "Sedentary (little/no exercise)",
        "Lightly active (1-3 days/week)",
        "Moderately active (3-5 days/week)",
        "Very active (6-7 days/week)",
        "Extremely active (athlete)",
    ])
with col6:
    goal = st.selectbox("Primary Goal", [
        "Maintain current weight",
        "Lose weight (fat loss)",
        "Gain weight (muscle building)",
        "Improve overall nutrition",
        "Athletic performance",
    ])
 
st.markdown('</div>', unsafe_allow_html=True)
 
# ── Metrics preview ───────────────────────────────────────────────────────────
bmi_val = calculate_bmi(weight, height)
cat, css_class, color = bmi_category(bmi_val)
bmr_val = calculate_bmr(weight, height, age, gender)
tdee_val = tdee(bmr_val, activity)
 
# Quick metric chips (live update)
st.markdown(f"""
<div class="metric-row">
  <div class="metric-chip">
    <div class="label">BMI</div>
    <div class="value">{bmi_val}</div>
    <div class="unit"><span class="bmi-badge {css_class}">{cat}</span></div>
  </div>
  <div class="metric-chip">
    <div class="label">BMR</div>
    <div class="value">{bmr_val:,}</div>
    <div class="unit">kcal / day</div>
  </div>
  <div class="metric-chip">
    <div class="label">TDEE</div>
    <div class="value">{tdee_val:,}</div>
    <div class="unit">kcal / day</div>
  </div>
  <div class="metric-chip">
    <div class="label">Body Weight</div>
    <div class="value">{weight}</div>
    <div class="unit">kg</div>
  </div>
  <div class="metric-chip">
    <div class="label">Height</div>
    <div class="value">{height}</div>
    <div class="unit">cm</div>
  </div>
</div>
""", unsafe_allow_html=True)
 
# ── Charts row ────────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns([1.1, 1, 1.2])
with c1:
    st.markdown('<div class="glass-card" style="padding:1.2rem 1rem;">', unsafe_allow_html=True)
    st.markdown('<div class="section-tag">BMI Gauge</div>', unsafe_allow_html=True)
    st.plotly_chart(bmi_gauge(bmi_val), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)
 
with c2:
    st.markdown('<div class="glass-card" style="padding:1.2rem 1rem;">', unsafe_allow_html=True)
    st.markdown('<div class="section-tag">Caloric Targets</div>', unsafe_allow_html=True)
    maintenance = tdee_val
    loss_cal    = tdee_val - 500
    gain_cal    = tdee_val + 500
    st.plotly_chart(calorie_bar(maintenance, loss_cal, gain_cal),
                    use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)
 
with c3:
    st.markdown('<div class="glass-card" style="padding:1.2rem 1rem;">', unsafe_allow_html=True)
    st.markdown('<div class="section-tag">Macro Split</div>', unsafe_allow_html=True)
    # Default balanced macro estimate for the donut
    protein_g = round(weight * 1.8)
    fat_g     = round(tdee_val * 0.28 / 9)
    carb_g    = round((tdee_val - protein_g * 4 - fat_g * 9) / 4)
    carb_g    = max(carb_g, 10)
    st.plotly_chart(macro_donut(protein_g, carb_g, fat_g),
                    use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)
 
# ── Generate button ───────────────────────────────────────────────────────────
st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)
_, btn_col, _ = st.columns([1, 2, 1])
with btn_col:
    generate = st.button("✨ Generate My Personalised Diet Plan")
 
# ── Result area ───────────────────────────────────────────────────────────────
if generate:
    prompt = build_prompt(age, height, weight, gender, bmi_val, cat, bmr_val, tdee_val, activity, goal)
 
    with st.spinner(""):
        # Animated progress placeholder
        progress_bar = st.progress(0)
        status_text  = st.empty()
        steps = [
            (15, "🔍  Analysing your health profile…"),
            (40, "🧮  Calculating nutritional requirements…"),
            (65, "📅  Crafting your 7-day meal plan…"),
            (85, "🌿  Personalising food recommendations…"),
            (95, "✨  Finalising your diet plan…"),
        ]
        for pct, msg in steps:
            progress_bar.progress(pct)
            status_text.markdown(
                f'<p style="text-align:center;color:rgba(255,255,255,0.6);font-size:0.9rem;">{msg}</p>',
                unsafe_allow_html=True,
            )
            time.sleep(0.45)
 
        try:
            response = model.generate_content(prompt)
            result   = response.text
        except Exception as e:
            result = None
            error  = str(e)
 
        progress_bar.progress(100)
        status_text.empty()
        progress_bar.empty()
 
    if result:
        st.markdown('<div class="section-tag" style="margin-top:1rem;">Your Personalised Plan</div>',
                    unsafe_allow_html=True)
        st.markdown(f'<div class="result-box">{result}</div>', unsafe_allow_html=True)
 
        # Download button
        st.markdown("<br>", unsafe_allow_html=True)
        _, dl_col, _ = st.columns([1, 2, 1])
        with dl_col:
            st.download_button(
                label="⬇️  Download My Diet Plan (txt)",
                data=result,
                file_name=f"NutriAI_Plan_{age}yr_{gender}.txt",
                mime="text/plain",
            )
    else:
        st.error(f"⚠️ Gemini API error: {error}")
        st.info("Tip: Check your API key quota at https://ai.dev/rate-limit")
 
# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  NutriAI is for informational purposes only. Always consult a registered dietitian or physician before making major dietary changes.<br>
  Powered by Google Gemini · Built with Streamlit
</div>
""", unsafe_allow_html=True)