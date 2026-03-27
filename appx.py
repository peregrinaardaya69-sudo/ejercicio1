import math
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Simulación M/M/1", layout="wide")

st.title("🚑 Sistema de Emergencias - Modelo M/M/1")

# =========================
# INPUTS
# =========================
st.sidebar.header("Parámetros")

lambd = st.sidebar.number_input("Tasa llegada λ", value=18.0)
mu = st.sidebar.number_input("Tasa servicio μ", value=24.0)
t_min = st.sidebar.number_input("Tiempo umbral (min)", value=8.0)
k = st.sidebar.number_input("Mín llamadas (k)", value=4)

if lambd >= mu:
    st.error("Sistema inestable: λ debe ser menor que μ")
    st.stop()

# =========================
# MODELO M/M/1
# =========================
rho = lambd / mu
p0 = 1 - rho
lq = rho**2 / (1 - rho)
l = rho / (1 - rho)
wq = lq / lambd
w = l / lambd

p_n = rho**k
t_horas = t_min / 60
p_wait = rho * math.exp(-(mu - lambd) * t_horas)

# =========================
# RESULTADOS
# =========================
st.subheader("Resultados")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Utilización", f"{rho:.2%}")
col2.metric("P0", f"{p0:.4f}")
col3.metric("Lq", f"{lq:.2f}")
col4.metric("L", f"{l:.2f}")

col5, col6, col7, col8 = st.columns(4)

col5.metric("Wq (min)", f"{wq*60:.2f}")
col6.metric("W (min)", f"{w*60:.2f}")
col7.metric(f"P(N≥{k})", f"{p_n:.4f}")
col8.metric(f"P(Wq>{t_min})", f"{p_wait:.4f}")

# =========================
# GRAFICO (PLOTLY)
# =========================
n_vals = list(range(0, 10))
p_vals = [(1 - rho) * (rho**n) for n in n_vals]

df = pd.DataFrame({"n": n_vals, "Probabilidad": p_vals})

fig = px.bar(df, x="n", y="Probabilidad", title="Distribución de estados Pn")
st.plotly_chart(fig)

# =========================
# SIMULACIÓN SIMPLE
# =========================
st.subheader("Simulación")

n = st.slider("Número de simulaciones", 100, 5000, 1000)

interarrivals = np.random.exponential(1/lambd, n)
services = np.random.exponential(1/mu, n)

arrival = np.cumsum(interarrivals)
start = np.zeros(n)
end = np.zeros(n)

for i in range(n):
    if i == 0:
        start[i] = arrival[i]
    else:
        start[i] = max(arrival[i], end[i-1])
    end[i] = start[i] + services[i]

wait = start - arrival

st.write("Espera promedio simulada (min):", round(wait.mean()*60, 2))

# =========================
# CONCLUSIÓN
# =========================
st.subheader("Conclusión")

if rho < 0.8:
    st.success("Sistema eficiente")
elif rho < 0.9:
    st.warning("Sistema con riesgo")
else:
    st.error("Sistema crítico")
