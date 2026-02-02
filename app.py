import streamlit as st
import pandas as pd
import plotly.express as px

# --- Carregamento dos dados ---
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

anos_disponiveis = sorted(df['ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

senioridades_disponiveis = sorted(df['senioridade'].unique())
senioridades_selecionadas = st.sidebar.multiselect("Senioridade", senioridades_disponiveis, default=senioridades_disponiveis)

contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect("Tipo de Contrato", contratos_disponiveis, default=contratos_disponiveis)

tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique())
tamanhos_selecionados = st.sidebar.multiselect("Tamanho da Empresa", tamanhos_disponiveis, default=tamanhos_disponiveis)

# --- Filtragem ---
df_filtrado = df[
    (df['ano'].isin(anos_selecionados)) & 
    (df['senioridade'].isin(senioridades_selecionadas)) & 
    (df['contrato'].isin(contratos_selecionados)) & 
    (df['tamanho_empresa'].isin(tamanhos_selecionados))
]

# --- Conteúdo Principal ---
st.title("🎲 Dashboard de Análise de Salários na Área de Dados")
st.markdown("Explore os dados salariais utilizando os filtros à esquerda.")

# --- Métricas Principais ---
st.subheader("Métricas gerais (Salário anual em USD)")

if not df_filtrado.empty:
    salario_medio = df_filtrado['usd'].mean()
    salario_maximo = df_filtrado['usd'].max()
    total_registros = df_filtrado.shape[0]
    cargo_mais_frequente = df_filtrado["cargo"].mode()[0]
else:
    salario_medio, salario_maximo, total_registros, cargo_mais_frequente = 0, 0, 0, "N/A"

col1, col2, col3, col4 = st.columns(4)
col1.metric("Salário médio", f"${salario_medio:,.0f}")
col2.metric("Salário máximo", f"${salario_maximo:,.0f}")
col3.metric("Total de registros", f"{total_registros:,}")
col4.metric("Cargo mais frequente", cargo_mais_frequente)

st.markdown("---")

# --- Gráficos ---
st.subheader("Gráficos")
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
    fig1 = px.bar(top_cargos, x='usd', y='cargo', orientation='h', title="Top 10 cargos por salário médio")
    st.plotly_chart(fig1, use_container_width=True)

with col_graf2:
    fig2 = px.histogram(df_filtrado, x='usd', nbins=30, title="Distribuição de salários")
    st.plotly_chart(fig2, use_container_width=True)

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
    fig3 = px.pie(remoto_contagem, names='remoto', values='count', title='Tipos de trabalho', hole=0.5)
    st.plotly_chart(fig3, use_container_width=True)

with col_graf4:
    df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
    media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
    fig4 = px.choropleth(media_ds_pais, locations='residencia_iso3', color='usd', title='Média Salarial por País')
    st.plotly_chart(fig4, use_container_width=True)

# --- Tabela ---
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)