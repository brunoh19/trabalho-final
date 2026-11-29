from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import io 
import graficos as g

st.set_page_config(page_title="Port Alder · Painel de Receita", layout="wide")

DADOS = Path(__file__).resolve().parent / "dados"


@st.cache_data
def carregar():
    semanal = pd.read_csv(DADOS / "semanal.csv", parse_dates=["week_start"])
    decisoes = pd.read_csv(DADOS / "decisoes.csv")
    cenarios = pd.read_csv(DADOS / "cenarios.csv")
    return semanal, decisoes, cenarios


semanal, decisoes, cenarios = carregar()

st.title("Painel de Receita · Port Alder")
st.caption("Associação de 14 hotéis · 2027–2028 · dados sintéticos")

with st.expander("Sobre este painel"):
    st.markdown("""
**Público:** a diretoria da associação de hoteleiros de Port Alder, que acompanha os 14 hotéis ao mesmo tempo. O gerente de um hotel também pode usar o painel: basta filtrar pelo hotel dele.

**Decisões que o painel ajuda a tomar:**
1. **Em quais hotéis intervir primeiro?** (aba *Concorrência*) Hotéis com RGI abaixo de 100 estão perdendo receita para os concorrentes diretos. O mapa mostra se o problema é de preço ou de ocupação.
2. **A política de preços semanal merece confiança?** (aba *Decisões de preço*) Compara o resultado da semana seguinte quando o hotel aumenta, mantém ou reduz o preço.
3. **Onde investir para melhorar a experiência do hóspede?** (aba *Hóspedes*) Mostra quais motivos concentram mais avaliações.
""")
    
st.sidebar.header("Filtros")
anos_disp = sorted(semanal["ano"].unique())
hoteis_disp = sorted(semanal["hotel_name"].unique())

with st.sidebar.form("filtros"):
    anos = st.multiselect("Ano", anos_disp, default=anos_disp)
    tiers = st.multiselect("Tier", g.ORDEM_TIER, default=g.ORDEM_TIER)
    hoteis = st.multiselect("Hotel", hoteis_disp, default=hoteis_disp)
    st.form_submit_button("Aplicar filtros")

# hotéis efetivamente selecionados (respeita o tier escolhido)
sel = semanal[semanal["tier"].isin(tiers) & semanal["hotel_name"].isin(hoteis)]
hoteis_sel = tuple(sorted(sel["hotel_name"].unique()))
anos_sel = tuple(sorted(anos))
f = sel[sel["ano"].isin(anos_sel)]

if f.empty:
    st.warning("Nenhum dado para os filtros escolhidos. Selecione ao menos um ano, um tier e um hotel.")
    st.stop()


@st.cache_data(show_spinner="Gerando gráfico...", max_entries=100)
def grafico_png(nome, anos, hoteis):
    """Cria o gráfico uma vez por combinação de filtros e guarda a imagem pronta (PNG)."""
    if nome in ("comparacao_tiers", "evolucao_eventos", "quadrantes"):
        base, col = semanal, "hotel_name"
    elif nome in ("resultado_decisoes", "desvio_mars"):
        base, col = decisoes, "hotel"
    else:
        base, col = cenarios, "hotel"
    dados = base[base["ano"].isin(anos) & base[col].isin(hoteis)]
    if dados.empty:
        return None
    fig = getattr(g, nome)(dados)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    return buf.getvalue()


def mostrar_grafico(nome):
    png = grafico_png(nome, anos_sel, hoteis_sel)
    if png is None:
        st.info("Sem dados para os filtros escolhidos.")
    else:
        st.image(png)


def calcular_kpis(f):
    disp, vend = f["available_rooms"].sum(), f["rooms_sold"].sum()
    com_nota = f["mean_rating"].notna()
    nota = (f["mean_rating"] * f["review_count"]).sum() / f.loc[com_nota, "review_count"].sum()
    rgi = (f["rgi"] * f["available_rooms"]).sum() / disp
    return {
        "Ocupação": f"{vend / disp:.1%}",
        "ADR (US$)": f"{f['room_revenue'].sum() / vend:,.0f}",
        "RevPAR (US$)": f"{f['room_revenue'].sum() / disp:,.0f}",
        "Receita total (US$ mi)": f"{f['total_revenue'].sum() / 1e6:,.1f}",
        "RGI médio": f"{rgi:.1f}",
        "Nota média": f"{nota:.2f}",
    }


def tabela_hoteis(f):
    f = f.assign(rgi_pond=f["rgi"] * f["available_rooms"])
    t = f.groupby(["hotel_name", "tier"], as_index=False).agg(
        vendidos=("rooms_sold", "sum"), disp=("available_rooms", "sum"),
        receita=("room_revenue", "sum"), total=("total_revenue", "sum"), rgi_pond=("rgi_pond", "sum"))
    t["Ocupação (%)"] = (100 * t["vendidos"] / t["disp"]).round(1)
    t["ADR (US$)"] = (t["receita"] / t["vendidos"]).round(0)
    t["RevPAR (US$)"] = (t["receita"] / t["disp"]).round(0)
    t["Receita total (US$)"] = t["total"].round(0)
    t["RGI médio"] = (t["rgi_pond"] / t["disp"]).round(1)
    t = t.rename(columns={"hotel_name": "Hotel", "tier": "Tier"})
    colunas = ["Hotel", "Tier", "Ocupação (%)", "ADR (US$)", "RevPAR (US$)", "Receita total (US$)", "RGI médio"]
    return t[colunas].sort_values("RGI médio", ascending=False)


kpis = calcular_kpis(f)
for coluna, (rotulo, valor) in zip(st.columns(len(kpis)), kpis.items()):
    coluna.metric(rotulo, valor)

secao = st.radio("Seção", ["Visão geral", "Concorrência", "Decisões de preço", "Hóspedes"],
                 horizontal=True, label_visibility="collapsed")

if secao == "Visão geral":
    mostrar_grafico("comparacao_tiers")
    mostrar_grafico("evolucao_eventos")
elif secao == "Concorrência":
    mostrar_grafico("quadrantes")
    st.subheader("Hotéis ordenados por RGI")
    st.dataframe(tabela_hoteis(f), hide_index=True)
elif secao == "Decisões de preço":
    mostrar_grafico("resultado_decisoes")
    mostrar_grafico("desvio_mars")
else:
    mostrar_grafico("cenarios_dist")

st.divider()
st.caption("Fonte: dataset Nice Rooms (Kaggle), sintético: as conclusões valem apenas para Port Alder. "
           "Indicadores ponderados (soma ÷ soma). O ano segue o início de cada semana.")