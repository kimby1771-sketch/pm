import math
import streamlit as st

st.set_page_config(page_title="Shaft Design EES Solver", layout="wide")

st.title("⚙️ Shaft Fatigue & Length Solver (EES Style)")
st.caption("پروژه طراحی اجزا ۱ — محاسبه طول مجاز شفت AB تحت بارگذاری خستگی")

# تقسیم صفحه به دو ستون: سمت چپ ورودی‌ها، سمت راست معادلات و جدول خروجی
col_input, col_output = st.columns([1, 1.3], gap="large")

with col_input:
  st.subheader("📥 1. Input Variables & Units")

  # 1. Power
  c1, c2 = st.columns([2, 1])
  power_val = c1.number_input("Power (P)", value=60.0, step=1.0)
  power_unit = c2.selectbox("Unit", ["hp", "W", "kW"], key="p_u")

  # 2. Eta
  c1, c2 = st.columns([2, 1])
  eta_val = c1.number_input("Efficiency / Transfer (η)", value=96.0, step=1.0)
  eta_unit = c2.selectbox("Unit", ["%", "frac"], key="e_u")

  # 3. Phi
  c1, c2 = st.columns([2, 1])
  phi_val = c1.number_input("Pressure Angle (φ)", value=25.0, step=0.5)
  phi_unit = c2.selectbox("Unit", ["deg", "rad"], key="phi_u")

  # 4. Temperature
  c1, c2 = st.columns([2, 1])
  temp_val = c1.number_input("Temperature (T)", value=125.0, step=5.0)
  temp_unit = c2.selectbox("Unit", ["°C", "°F", "K"], key="t_u")

  # 5. Sut
  c1, c2 = st.columns([2, 1])
  sut_val = c1.number_input("Ultimate Strength (Sut)", value=690.0, step=10.0)
  sut_unit = c2.selectbox("Unit", ["MPa", "GPa", "ksi"], key="s_u")

  # 6. Reliability
  c1, c2 = st.columns([2, 1])
  r_val = c1.number_input("Reliability (R)", value=90.0, step=1.0)
  r_unit = c2.selectbox("Unit", ["%", "frac"], key="r_u")

  # 7 & 8. Speed 1 & Life 1
  c1, c2, c3 = st.columns([1.5, 1, 1.5])
  n1_val = c1.number_input("Speed n1", value=50.0, step=10.0)
  n1_unit = c2.selectbox("Unit", ["rpm", "rps", "rad/s"], key="n1_u")
  N1_val = c3.number_input("Cycles N1", value=900.0, step=100.0)

  # 9 & 10. Speed 2 & Life 2
  c1, c2, c3 = st.columns([1.5, 1, 1.5])
  n2_val = c1.number_input("Speed n2", value=150.0, step=10.0)
  n2_unit = c2.selectbox("Unit", ["rpm", "rps", "rad/s"], key="n2_u")
  N2_val = c3.number_input("Cycles N2", value=20000.0, step=1000.0)

# --- تبدیل واحدها به واحد استاندارد محاسبات ---
power_w = (
    power_val * 745.7
    if power_unit == "hp"
    else (power_val * 1000.0 if power_unit == "kW" else power_val)
)
eta = eta_val / 100.0 if eta_unit == "%" else eta_val
phi_rad = math.radians(phi_val) if phi_unit == "deg" else phi_val
temperature = (
    (temp_val - 32.0) / 1.8
    if temp_unit == "°F"
    else (temp_val - 273.15 if temp_unit == "K" else temp_val)
)
sut = (
    sut_val * 1000.0
    if sut_unit == "GPa"
    else (sut_val * 6.894757 if sut_unit == "ksi" else sut_val)
)
R_percent = r_val * 100.0 if r_unit == "frac" else r_val

speed_conv = {"rpm": 1.0, "rps": 60.0, "rad/s": 60.0 / (2.0 * math.pi)}
n1 = n1_val * speed_conv[n1_unit]
n2 = n2_val * speed_conv[n2_unit]
N1, N2 = N1_val, N2_val

# --- پارامترهای ثابت و محاسبات ---
alpha_c, alpha_d = 0.5, 0.5
sy = 0.5 * sut
d_base, d_crit = 20.0, 20.0
r_c, r_d = 0.5 * 3.0 * d_base, 0.5 * 4.0 * d_base
kf, ny_static, theory_ratio, k_geom = 1.6, 3.2, 1.3, 0.22

se_prime = 0.5 * sut
ka = 1.58 * (sut**-0.085)
kb = 1.24 * (d_crit**-0.107)
kc = 1.0
temp_f = temperature * 1.8 + 32.0
kd = (
    0.975
    + 0.432e-3 * temp_f
    - 0.115e-5 * (temp_f**2)
    + 0.104e-8 * (temp_f**3)
    - 0.595e-12 * (temp_f**4)
)
z_table = {50.0: 0.0, 90.0: 1.288, 95.0: 1.645, 99.0: 2.326, 99.9: 3.091}
za = z_table.get(R_percent, 1.288)
ke = 1.0 - 0.08 * za
se = ka * kb * kc * kd * ke * se_prime

sigma_max_allow = sy / ny_static
r_sq = theory_ratio**2
a_q, b_q, c_q = 1.0 - r_sq, -2.0, 1.0 - r_sq
disc = max(0.0, b_q**2 - 4.0 * a_q * c_q)
u_xy = (-b_q + math.sqrt(disc)) / (2.0 * a_q)

ratio_sig = u_xy * (se / sy)
sigma_m_op = sigma_max_allow / (1.0 + ratio_sig)
sigma_a_op = ratio_sig * sigma_m_op

f_sn = 0.844
a_sn = ((f_sn * sut) ** 2) / se
b_sn = -(1.0 / 3.0) * math.log10((f_sn * sut) / se)
sf1 = a_sn * (N1**b_sn) if N1 >= 1000.0 else f_sn * sut
sf2 = a_sn * (N2**b_sn) if N2 >= 1000.0 else f_sn * sut

r_sf = sf1 / sf2
km = ((r_sf - (n2 / n1)) * n1 * sut) / (r_sf - 1.0)
n_op = km / sigma_m_op

torque_op = (60.0 * power_w / (2.0 * math.pi * n_op)) * 1000.0
moment_op = (sigma_a_op * math.pi * (d_crit**3)) / (32.0 * kf)

wt_c = (eta * alpha_c * torque_op) / r_c
f_res_c = math.hypot(wt_c, wt_c * math.tan(phi_rad))
wt_d = (eta * alpha_d * torque_op) / r_d
f_res_d = math.hypot(wt_d, wt_d * math.tan(phi_rad))

length_ab = moment_op / (k_geom * (f_res_c + f_res_d))

# --- نمایش خروجی‌ها شبیه پنجره Solution در EES ---
with col_output:
  st.subheader("📊 2. EES Solution Table")

  st.success(f"**Final Shaft Length ($L_{{AB}}$):** `{length_ab:.2f} mm`")

  results_data = {
      "Variable": [
          "Se (Endurance Limit)",
          "ka, kb, kd, ke",
          "σ'a (Alternating Stress)",
          "σ'm (Midrange Stress)",
          "n_op (Operating Speed)",
          "T_op (Operating Torque)",
          "M_op (Allowable Moment)",
          "L_AB (Shaft Length)",
      ],
      "Value": [
          f"{se:.2f}",
          f"{ka:.3f}, {kb:.3f}, {kd:.3f}, {ke:.3f}",
          f"{sigma_a_op:.2f}",
          f"{sigma_m_op:.2f}",
          f"{n_op:.2f}",
          f"{torque_op / 1000.0:.2f}",
          f"{moment_op / 1000.0:.2f}",
          f"{length_ab:.2f}",
      ],
      "Unit": [
          "MPa",
          "-",
          "MPa",
          "MPa",
          "rpm",
          "N·m",
          "N·m",
          "mm",
      ],
  }
  st.table(results_data)

  with st.expander("📐 View Governing Equations (EES Equations Window)"):
    st.latex(r"S_e = k_a \, k_b \, k_c \, k_d \, k_e \, S'_e")
    st.latex(r"\sigma'_a + \sigma'_m = \frac{S_y}{n_y}")
    st.latex(
        r"\frac{\sigma'_a / S_e + \sigma'_m / S_y}{\sqrt{(\sigma'_a / S_e)^2 +"
        r" (\sigma'_m / S_y)^2}} = 1.3"
    )
    st.latex(r"T = \frac{60 P}{2\pi n_{op}}, \quad L_{AB} = \frac{M_{op}}{k_{geom}(F_C + F_D)}")
