import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(page_title="Dashboard Barbearia", layout="wide")

np.random.seed(42)

datas = pd.date_range("2025-07-01", "2025-07-31", freq="D")

atendimentos = []
valores_sexta_sabado = set()

for data in datas:
    if data.weekday() in [4, 5]:
        while True:
            valor = np.random.randint(5, 15)
            if valor not in valores_sexta_sabado:
                valores_sexta_sabado.add(valor)
                atendimentos.append(valor)
                break
    else:
        atendimentos.append(np.random.randint(1, 8))

dias_semana = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]

df = pd.DataFrame({
    "Dia": datas.day,
    "Semana": ((datas.day - 1) // 7 + 1),
    "DiaSemana": [dias_semana[d.weekday()] for d in datas],
    "Atendimentos": atendimentos
})

total_atendimentos = df["Atendimentos"].sum()
media_diaria = int(round(df["Atendimentos"].mean()))
media_semanal = int(round(df.groupby("Semana")["Atendimentos"].sum().mean()))
dia_mais_atendimentos = df.loc[df["Atendimentos"].idxmax()]
dia_semana_mais_media = df.groupby("DiaSemana")["Atendimentos"].mean().idxmax()

st.markdown("<h1 style='text-align: center; color:#FFFFFF;'>Dashboard Barbearia</h1>", unsafe_allow_html=True)
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total atendimentos", f"{total_atendimentos}")
col2.metric("Média diária", f"{media_diaria}")
col3.metric("Média semanal", f"{media_semanal}")
col4.metric("Dia mais movimentado", f"{dia_mais_atendimentos['Dia']}/07 ({dia_mais_atendimentos['DiaSemana']}) - {dia_mais_atendimentos['Atendimentos']}")
col5.metric("Dia da semana mais movimentado", f"{dia_semana_mais_media}")
vista = st.radio("", ["Dia", "Semana"], horizontal=True, label_visibility="collapsed")

if vista == "Dia":
    plot_df = df.copy()
    plot_df["Tooltip"] = plot_df.apply(lambda row: f"Dia {row['Dia']:02d} ({row['DiaSemana']})<br>Atendimentos: {row['Atendimentos']}", axis=1)
    x_col = "Dia"
    y_col = "Atendimentos"
    hover_col = "Tooltip"
    titulo = "Atendimentos por dia"
    x_label = "Dias do mês"
elif vista == "Semana":
    plot_df = df.groupby("Semana")["Atendimentos"].sum().reset_index()
    plot_df["Tooltip"] = plot_df.apply(lambda row: f"Semana {row['Semana']}<br>Atendimentos: {row['Atendimentos']}", axis=1)
    plot_df["Semana"] = plot_df["Semana"].apply(lambda x: f"Semana {x}")
    x_col = "Semana"
    y_col = "Atendimentos"
    hover_col = "Tooltip"
    titulo = "Atendimentos por Semana"
    x_label = "Semanas"

col_graf1, col_graf2 = st.columns(2)

fig_line = px.line(
    plot_df,
    x=x_col,
    y=y_col,
    title=titulo,
    hover_data={hover_col: True},
    labels={y_col: "Atendimentos"},
)

fig_line.update_traces(
    line=dict(color="#9467bd", width=3, shape='spline'),
    mode="lines+markers",
    marker=dict(size=8, color="#FFFFFF", line=dict(width=2, color="#9467bd")),
    hovertemplate='%{customdata[0]}<extra></extra>'
)

fig_line.update_layout(
    template="plotly_dark",
    title=dict(text=titulo, x=0.5, font=dict(size=22, color="white")),
    font=dict(size=14, color="white"),
    margin=dict(l=50, r=50, t=80, b=50),
    xaxis=dict(showgrid=False, linecolor="#555", tickfont=dict(size=12, color="white"),
               title=dict(text=x_label, font=dict(size=14, color="white"))),
    yaxis=dict(showgrid=True, gridcolor="#333", zeroline=False, tickfont=dict(size=12, color="white"),
               title=dict(text="Atendimentos", font=dict(size=14, color="white")))
)

col_graf1.plotly_chart(fig_line, use_container_width=True)

barras_df = df.groupby("DiaSemana")["Atendimentos"].mean().reset_index()
barras_df["Atendimentos"] = barras_df["Atendimentos"].round().astype(int)
barras_df["Tooltip"] = barras_df.apply(
    lambda row: f"{row['DiaSemana']}<br>Atendimentos médios: {row['Atendimentos']}", axis=1
)
barras_df = barras_df.sort_values("Atendimentos")

fig_bar = px.bar(
    barras_df,
    x="DiaSemana",
    y="Atendimentos",
    text="Atendimentos",
    title="Média de atendimentos por dia da semana",
    labels={"Atendimentos":"Média"},
    hover_data={"Tooltip": True, "DiaSemana": False, "Atendimentos": False},
)

fig_bar.update_traces(
    marker_color="#9467bd",
    texttemplate="%{text:.0f}",
    textposition="outside",
    hovertemplate="%{customdata[0]}<extra></extra>"
)

y_max = barras_df["Atendimentos"].max() + 2
fig_bar.update_layout(
    template="plotly_dark",
    title=dict(x=0.5, font=dict(size=22, color="white")),
    xaxis=dict(tickfont=dict(color="white")),
    yaxis=dict(tickfont=dict(color="white"), range=[0, y_max])
)

col_graf2.plotly_chart(fig_bar, use_container_width=True)
