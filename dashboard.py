"""
Dashboard Analytics - DynamusCRM
Sistema de navegação entre múltiplos dashboards
"""
import streamlit as st

# Configuração da página principal
st.set_page_config(
    page_title="DynamusCRM - Dashboards",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================================
# DEFINIÇÃO DAS PÁGINAS/DASHBOARDS
# ========================================

# Dashboard Principal (Analytics Geral)
# URL: /rpt_m3t5k7p2x (nome ofuscado)
principal = st.Page(
    "dashboards/principal.py",
    title="Dashboard Principal",
    icon="📊",
    url_path="rpt_m3t5k7p2x"
)

# Dashboard Alma de Vendas (Foco em Vendas)
# URL: /rpt_x9k2m7p5q (nome ofuscado)
alma_vendas = st.Page(
    "dashboards/alma_de_vendas.py",
    title="Alma de Vendas",
    icon="💰",
    url_path="rpt_x9k2m7p5q"
)

# Dashboard Bora Vender (Foco em Vendas)
# URL: /rpt_v8h4n2d9w (nome ofuscado)
bora_vender = st.Page(
    "dashboards/bora_vender.py",
    title="Bora Vender",
    icon="🚀",
    url_path="rpt_v8h4n2d9w"
)

# ========================================
# AQUI VOCÊ PODE ADICIONAR MAIS DASHBOARDS
# ========================================
# Exemplo:
# relatorio_financeiro = st.Page(
#     "dashboards/relatorio_financeiro.py",
#     title="Relatório Financeiro",
#     icon="💵"
# )
#
# performance_equipe = st.Page(
#     "dashboards/performance_equipe.py",
#     title="Performance da Equipe",
#     icon="👥"
# )

# ========================================
# CONFIGURAÇÃO DA NAVEGAÇÃO
# ========================================

# Configuração de navegação
# Navegação oculta na subpágina via CSS (ver alma_de_vendas.py e bora_vender.py)
pg = st.navigation([principal, alma_vendas, bora_vender])

# ========================================
# EXECUTAR A NAVEGAÇÃO
# ========================================
pg.run()

# ========================================
# NOTAS PARA ADICIONAR NOVOS DASHBOARDS:
# ========================================
# 1. Crie um novo arquivo .py dentro da pasta dashboards/
# 2. Defina a página usando st.Page() acima
# 3. Adicione a página no dicionário de navegação
# 4. A URL será automaticamente criada baseada no título
#    Exemplo: "Alma de Vendas" -> /alma_de_vendas
#
# URLs disponíveis:
# - /rpt_m3t5k7p2x (Dashboard Principal - URL ofuscada)
# - /rpt_x9k2m7p5q (Alma de Vendas - URL ofuscada)
# - /rpt_v8h4n2d9w (Bora Vender - URL ofuscada)
#
# Para acessar:
# http://aef.ealimkt.com.br/rpt_m3t5k7p2x (Dashboard Principal)
# http://aef.ealimkt.com.br/rpt_x9k2m7p5q (Alma de Vendas)
# http://aef.ealimkt.com.br/rpt_v8h4n2d9w (Bora Vender)
