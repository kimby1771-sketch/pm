import math
import streamlit as st

st.set_page_config(page_title="Shaft Fatigue & Length Calculator", layout="wide")

st.title("⚙️ Shaft Fatigue & Length Calculator")
st.caption("Shaft AB Fatigue Design & Length Calculation — Step-by-Step Results")

col_input, col_output = st.columns([1, 1.35], gap="large")

with col_input:
  st.subheader("📥 1. Input Variables & Units")

  c1, c2 = st.columns([2, 1])
  power_val = c1.number_input("Power (P)", value=60.0, step=1.0)
  power_unit = c2.selectbox("Unit", ["hp", "W", "kW"], key="p_u")

  c1, c2 = st.columns([2, 1])
  eta_val = c1.number_input("Efficiency / Transfer (η)", value=96.0, step=1.0)
  eta_unit = c2.selectbox("Unit", ["%", "frac"], key="e_u")

  c1, c2 = st.columns([2, 1])
  phi_val = c1.number_input("Pressure Angle (φ)", value=25.0, step=0.5)
  phi_unit = c2.selectbox("Unit", ["deg", "rad"], key="phi_u")

  c1, c2 = st.columns([2, 1])
  temp_val = c1.number_input("Temperature (T)", value=125.0, step=5.0)
  temp_unit = c2.selectbox("Unit", ["°C", "°F", "K"], key="t_u")

  c1, c2 = st.columns([2, 1])
  sut_val = c1.number_input("Ultimate Strength (Sut)", value=690.0, step=10.0)
  sut_unit = c2.selectbox("Unit", ["MPa", "GPa", "ksi"], key="s_u")

  c1, c2 = st.columns([2, 1])
  r_val = c1.number_input("Reliability (R)", value=90.0, step=1.0)
  r_unit = c2.selectbox("Unit", ["%", "frac"], key="r_u")

  c1, c2, c3 = st.columns([1.5, 1, 1.5])
  n1_val = c1.number_input("Speed n1", value=50.0, step=10.0)
  n1_unit = c2.selectbox("Unit", ["rpm", "rps", "rad/s"], key="n1_u")
  N1_val = c3.number_input("Cycles N1", value=900.0, step=100.0)

  c1, c2, c3 = st.columns([1.5, 1, 1.5])
  n2_val = c1.number_input("Speed n2", value=150.0, step=10.0)
  n2_unit = c2.selectbox("Unit", ["rpm", "rps", "rad/s"], key="n2_u")
  N2_val = c3.number_input("Cycles N2", value=20000.0, step=1000.0)

# --- Unit Conversions ---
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

# --- Standard & Geometry Parameters ---
alpha_c, alpha_d = 0.5, 0.5
sy = 0.5 * sut
d_base, d_crit = 20.0, 20.0
r_c, r_d = 0.5 * 3.0 * d_base, 0.5 * 4.0 * d_base
kf, ny_static, theory_ratio, k_geom = 1.6, 3.2, 1.3, 0.22

# --- Step 1: Marin Factors & Endurance Limit ---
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

# --- Step 2: Operating Stresses ---
# From (X + Y)^2 / (X^2 + Y^2) = r^2, where X = sigma_a'/Se and Y = sigma_m'/Sy:
# (1 - r^2) * u^2 - 2*u + (1 - r^2) = 0  ==>  u = (2 - sqrt(4 - 4*(1-r^2)^2)) / (2*(1-r^2))
sigma_max_allow = sy / ny_static
r_sq = theory_ratio**2
denom_q = 2.0 * (1.0 - r_sq)
disc = max(0.0, 4.0 - 4.0 * ((1.0 - r_sq) ** 2))
u_xy = (2.0 - math.sqrt(disc)) / denom_q if abs(denom_q) > 1e-12 else 1.0

ratio_sig = abs(u_xy) * (se / sy)
sigma_m_op = sigma_max_allow / (1.0 + ratio_sig)
sigma_a_op = ratio_sig * sigma_m_op

# --- Step 3: Finite Life & Operating Speed ---
f_sn = 0.844
a_sn = ((f_sn * sut) ** 2) / se
b_sn = -(1.0 / 3.0) * math.log10((f_sn * sut) / se)
sf1 = a_sn * (N1**b_sn) if N1 >= 1000.0 else f_sn * sut
sf2 = a_sn * (N2**b_sn) if N2 >= 1000.0 else f_sn * sut

r_sf = sf1 / sf2
km = ((r_sf - (n2 / n1)) * n1 * sut) / (r_sf - 1.0)
n_op = km / sigma_m_op

# --- Step 4: Torque, Gear Forces, Moment & Shaft Length ---
torque_op_nmm = (60.0 * power_w / (2.0 * math.pi * n_op)) * 1000.0
torque_op_nm = torque_op_nmm / 1000.0
moment_op_nmm = (sigma_a_op * math.pi * (d_crit**3)) / (32.0 * kf)
moment_op_nm = moment_op_nmm / 1000.0

wt_c = (eta * alpha_c * torque_op_nmm) / r_c
wr_c = wt_c * math.tan(phi_rad)
f_res_c = math.hypot(wt_c, wr_c)

wt_d = (eta * alpha_d * torque_op_nmm) / r_d
wr_d = wt_d * math.tan(phi_rad)
f_res_d = math.hypot(wt_d, wr_d)

length_ab = moment_op_nmm / (k_geom * (f_res_c + f_res_d))

# --- Display Results & All Calculations ---
with col_output:
  st.subheader("📊 2. Results")
  st.success(f"**Final Shaft Length ($L_{{AB}}$):** `{length_ab:.2f} mm`")

  results_data = {
      "Quantity": [
          "Power (P)",
          "Yield Strength (Sy)",
          "Rotary-Beam Endurance Limit (Se')",
          "Corrected Endurance Limit (Se)",
          "Alternating Stress (σ'a)",
          "Midrange Stress (σ'm)",
          "Operating Speed (n_op)",
          "Operating Torque (T_op)",
          "Allowable Moment (M_op)",
          "Gear C Resultant Force (F_C)",
          "Gear D Resultant Force (F_D)",
          "Shaft Length (L_AB)",
      ],
      "Value": [
          f"{power_w:.2f}",
          f"{sy:.2f}",
          f"{se_prime:.2f}",
          f"{se:.2f}",
          f"{sigma_a_op:.2f}",
          f"{sigma_m_op:.2f}",
          f"{n_op:.2f}",
          f"{torque_op_nm:.2f}",
          f"{moment_op_nm:.2f}",
          f"{f_res_c:.2f}",
          f"{f_res_d:.2f}",
          f"{length_ab:.2f}",
      ],
      "Unit": [
          "W",
          "MPa",
          "MPa",
          "MPa",
          "MPa",
          "MPa",
          "rpm",
          "N·m",
          "N·m",
          "N",
          "N",
          "mm",
      ],
  }
  st.table(results_data)

  st.subheader("🧮 3. Step-by-Step Calculations")

  with st.expander("Step 1: Marin Factors & Endurance Limit (Se)", expanded=True):
    st.latex(rf"S_y = 0.5 S_{{ut}} = {sy:.2f}\text{{ MPa}}, \quad S'_e = 0.5 S_{{ut}} = {se_prime:.2f}\text{{ MPa}}")
    st.latex(rf"k_a = 1.58 S_{{ut}}^{{-0.085}} = {ka:.4f}")
    st.latex(rf"k_b = 1.24 d_{{crit}}^{{-0.107}} = {kb:.4f}")
    st.latex(rf"T_F = 1.8 T_C + 32 = {temp_f:.2f}^\circ\text{{F}} \implies k_d = {kd:.4f}")
    st.latex(rf"z_a = {za:.3f} \implies k_e = 1 - 0.08 z_a = {ke:.4f}")
    st.latex(rf"S_e = k_a k_b k_c k_d k_e S'_e = {se:.2f}\text{{ MPa}}")

  with st.expander("Step 2: Operating Stresses (σ'a & σ'm)", expanded=True):
    st.latex(rf"\sigma_{{a}}' + \sigma_{{m}}' = \frac{{S_y}}{{n_y}} = \frac{{{sy:.2f}}}{{{ny_static}}} = {sigma_max_allow:.2f}\text{{ MPa}}")
    st.latex(rf"u = \frac{{X}}{{Y}} = {u_xy:.4f}, \quad \frac{{\sigma_{{a}}'}}{{\sigma_{{m}}'}} = {ratio_sig:.4f}")
    st.latex(rf"\sigma_{{m}}' = {sigma_m_op:.2f}\text{{ MPa}}, \quad \sigma_{{a}}' = {sigma_a_op:.2f}\text{{ MPa}}")

  with st.expander("Step 3: S-N Curve & Operating Speed (n_op)", expanded=True):
    st.latex(rf"a_{{SN}} = {a_sn:.2f}\text{{ MPa}}, \quad b_{{SN}} = {b_sn:.4f}")
    st.latex(rf"S_{{f1}} = {sf1:.2f}\text{{ MPa}}, \quad S_{{f2}} = {sf2:.2f}\text{{ MPa}}")
    st.latex(rf"K_m = {km:.2f}, \quad n_{{op}} = \frac{{K_m}}{{\sigma_{{m}}'}} = {n_op:.2f}\text{{ rpm}}")

  with st.expander("Step 4: Torque, Gear Forces & Shaft Length (L_AB)", expanded=True):
    st.latex(rf"T_{{op}} = \frac{{60 P}}{{2\pi n_{{op}}}} = {torque_op_nm:.2f}\text{{ N}}\cdot\text{{m}}, \quad M_{{op}} = \frac{{\sigma_{{a}}' \pi d_{{crit}}^3}}{{32 K_f}} = {moment_op_nm:.2f}\text{{ N}}\cdot\text{{m}}")
    st.latex(rf"W_{{tC}} = {wt_c:.2f}\text{{ N}}, \; W_{{rC}} = {wr_c:.2f}\text{{ N}} \implies F_C = {f_res_c:.2f}\text{{ N}}")
    st.latex(rf"W_{{tD}} = {wt_d:.2f}\text{{ N}}, \; W_{{rD}} = {wr_d:.2f}\text{{ N}} \implies F_D = {f_res_d:.2f}\text{{ N}}")
    st.latex(rf"L_{{AB}} = \frac{{M_{{op}}}}{{k_{{geom}}(F_C + F_D)}} = {length_ab:.2f}\text{{ mm}}")
  


  
