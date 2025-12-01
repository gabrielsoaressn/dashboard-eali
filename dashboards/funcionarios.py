import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import psycopg2

# Configuração da página
st.set_page_config(
    page_title="Dashboard Funcionários - Eali",
    page_icon="👥",
    layout="wide"
)

# Conexão com o banco de dados
@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host="172.17.0.1",
        database="metricsdb",
        user="metricsuser",
        password="Metrics2024",
        port="5432"
    )

@st.cache_data(ttl=300)
def load_tasks():
    conn = get_connection()
    query = """
        SELECT
            id, task_id, title, description,
            assignee_name, assignee_email,
            project_name, status, done, archived,
            created_at, updated_at, completed_at,
            due_at, started_at, comment_count
        FROM blue_tasks
        ORDER BY created_at DESC
    """
    df = pd.read_sql(query, conn)
    return df

@st.cache_data(ttl=300)
def load_deployments():
    conn = get_connection()
    query = """
        SELECT * FROM dora_deployments
        ORDER BY deployment_timestamp DESC
    """
    df = pd.read_sql(query, conn)
    return df

@st.cache_data(ttl=300)
def load_sonar_metrics():
    conn = get_connection()
    query = """
        SELECT * FROM sonarcloud_metrics
        ORDER BY timestamp DESC
    """
    df = pd.read_sql(query, conn)
    return df

def extract_responsible(title):
    """Extrai o responsável do título da tarefa (após o |)"""
    if pd.isna(title):
        return "Não atribuído"
    parts = str(title).split('|')
    if len(parts) > 1:
        return parts[-1].strip()
    return "Não atribuído"

def extract_task_type(title):
    """Extrai o tipo de tarefa do título (antes do |)"""
    if pd.isna(title):
        return "Outros"
    parts = str(title).split('|')
    return parts[0].strip()

# Título principal
st.title("👥 Dashboard de Análise de Funcionários - Eali")
st.markdown("---")

# Carregar dados
try:
    df_tasks = load_tasks()
    df_deployments = load_deployments()
    df_sonar = load_sonar_metrics()

    # Processar dados de tarefas
    df_tasks['responsavel'] = df_tasks['title'].apply(extract_responsible)
    df_tasks['tipo_tarefa'] = df_tasks['title'].apply(extract_task_type)
    df_tasks['created_at'] = pd.to_datetime(df_tasks['created_at'])
    df_tasks['semana'] = df_tasks['created_at'].dt.isocalendar().week
    df_tasks['mes'] = df_tasks['created_at'].dt.month
    df_tasks['dia_semana'] = df_tasks['created_at'].dt.day_name()

    # Sidebar com filtros
    st.sidebar.header("🔍 Filtros")

    # Filtro de período
    min_date = df_tasks['created_at'].min().date()
    max_date = df_tasks['created_at'].max().date()

    date_range = st.sidebar.date_input(
        "Período",
        value=(max_date - timedelta(days=30), max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Filtro de responsável
    responsaveis = ['Todos'] + sorted(df_tasks['responsavel'].unique().tolist())
    responsavel_selecionado = st.sidebar.selectbox("Responsável", responsaveis)

    # Filtro de status
    status_options = ['Todos'] + df_tasks['status'].unique().tolist()
    status_selecionado = st.sidebar.selectbox("Status", status_options)

    # Aplicar filtros
    df_filtered = df_tasks.copy()

    if len(date_range) == 2:
        df_filtered = df_filtered[
            (df_filtered['created_at'].dt.date >= date_range[0]) &
            (df_filtered['created_at'].dt.date <= date_range[1])
        ]

    if responsavel_selecionado != 'Todos':
        df_filtered = df_filtered[df_filtered['responsavel'] == responsavel_selecionado]

    if status_selecionado != 'Todos':
        df_filtered = df_filtered[df_filtered['status'] == status_selecionado]

    # Métricas principais
    st.header("📊 Métricas Gerais")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total de Tarefas", len(df_filtered))

    with col2:
        tarefas_concluidas = df_filtered[df_filtered['done'] == True].shape[0]
        st.metric("Tarefas Concluídas", tarefas_concluidas)

    with col3:
        tarefas_pendentes = df_filtered[df_filtered['done'] == False].shape[0]
        st.metric("Tarefas Pendentes", tarefas_pendentes)

    with col4:
        num_responsaveis = df_filtered['responsavel'].nunique()
        st.metric("Responsáveis Ativos", num_responsaveis)

    st.markdown("---")

    # Gráficos em duas colunas
    col1, col2 = st.columns(2)

    with col1:
        # Gráfico de tarefas por responsável
        st.subheader("📈 Tarefas por Responsável")
        df_resp = df_filtered['responsavel'].value_counts().head(15).reset_index()
        df_resp.columns = ['Responsável', 'Quantidade']

        fig_resp = px.bar(
            df_resp,
            x='Quantidade',
            y='Responsável',
            orientation='h',
            color='Quantidade',
            color_continuous_scale='Blues'
        )
        fig_resp.update_layout(height=400, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig_resp, use_container_width=True)

    with col2:
        # Gráfico de tipos de tarefa
        st.subheader("📋 Tipos de Tarefa")
        df_tipo = df_filtered['tipo_tarefa'].value_counts().head(10).reset_index()
        df_tipo.columns = ['Tipo', 'Quantidade']

        fig_tipo = px.pie(
            df_tipo,
            values='Quantidade',
            names='Tipo',
            hole=0.4
        )
        fig_tipo.update_layout(height=400)
        st.plotly_chart(fig_tipo, use_container_width=True)

    st.markdown("---")

    # Linha do tempo de tarefas
    st.subheader("📅 Evolução de Tarefas ao Longo do Tempo")
    df_timeline = df_filtered.groupby(df_filtered['created_at'].dt.date).size().reset_index()
    df_timeline.columns = ['Data', 'Tarefas']

    fig_timeline = px.area(
        df_timeline,
        x='Data',
        y='Tarefas',
        title='Tarefas Criadas por Dia'
    )
    fig_timeline.update_layout(height=350)
    st.plotly_chart(fig_timeline, use_container_width=True)

    # Análise por dia da semana
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📆 Distribuição por Dia da Semana")
        dias_ordem = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dias_pt = {'Monday': 'Segunda', 'Tuesday': 'Terça', 'Wednesday': 'Quarta',
                   'Thursday': 'Quinta', 'Friday': 'Sexta', 'Saturday': 'Sábado', 'Sunday': 'Domingo'}

        df_dia = df_filtered['dia_semana'].value_counts().reindex(dias_ordem).reset_index()
        df_dia.columns = ['Dia', 'Quantidade']
        df_dia['Dia'] = df_dia['Dia'].map(dias_pt)

        fig_dia = px.bar(
            df_dia,
            x='Dia',
            y='Quantidade',
            color='Quantidade',
            color_continuous_scale='Viridis'
        )
        fig_dia.update_layout(height=350)
        st.plotly_chart(fig_dia, use_container_width=True)

    with col2:
        st.subheader("✅ Status das Tarefas")
        df_status = df_filtered['status'].value_counts().reset_index()
        df_status.columns = ['Status', 'Quantidade']

        fig_status = px.pie(
            df_status,
            values='Quantidade',
            names='Status',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_status.update_layout(height=350)
        st.plotly_chart(fig_status, use_container_width=True)

    st.markdown("---")

    # Heatmap de produtividade
    st.subheader("🔥 Mapa de Calor - Produtividade Semanal")

    df_filtered['hora'] = df_filtered['created_at'].dt.hour
    df_heatmap = df_filtered.groupby(['dia_semana', 'hora']).size().unstack(fill_value=0)

    # Reordenar dias
    dias_ordem_pt = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
    df_heatmap.index = df_heatmap.index.map(dias_pt)
    df_heatmap = df_heatmap.reindex(dias_ordem_pt)

    fig_heat = px.imshow(
        df_heatmap,
        labels=dict(x="Hora do Dia", y="Dia da Semana", color="Tarefas"),
        aspect="auto",
        color_continuous_scale='YlOrRd'
    )
    fig_heat.update_layout(height=350)
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("---")

    # Métricas DORA (se houver dados)
    if not df_deployments.empty:
        st.header("🚀 Métricas DORA - Deployments")

        col1, col2, col3 = st.columns(3)

        with col1:
            total_deploys = len(df_deployments)
            st.metric("Total de Deployments", total_deploys)

        with col2:
            success_rate = (df_deployments['status'] == 'success').mean() * 100
            st.metric("Taxa de Sucesso", f"{success_rate:.1f}%")

        with col3:
            avg_lead_time = df_deployments['lead_time_minutes'].mean()
            st.metric("Lead Time Médio", f"{avg_lead_time:.0f} min")

        # Gráfico de deployments ao longo do tempo
        df_deployments['deployment_timestamp'] = pd.to_datetime(df_deployments['deployment_timestamp'])
        df_deploy_time = df_deployments.groupby(df_deployments['deployment_timestamp'].dt.date).size().reset_index()
        df_deploy_time.columns = ['Data', 'Deployments']

        fig_deploy = px.line(
            df_deploy_time,
            x='Data',
            y='Deployments',
            title='Deployments por Dia',
            markers=True
        )
        fig_deploy.update_layout(height=300)
        st.plotly_chart(fig_deploy, use_container_width=True)

    st.markdown("---")

    # Métricas SonarCloud (se houver dados)
    if not df_sonar.empty:
        st.header("🔍 Métricas de Qualidade - SonarCloud")

        col1, col2, col3, col4 = st.columns(4)

        latest_sonar = df_sonar.iloc[0]

        with col1:
            st.metric("Bugs", int(latest_sonar['bugs']))

        with col2:
            st.metric("Vulnerabilidades", int(latest_sonar['vulnerabilities']))

        with col3:
            st.metric("Code Smells", int(latest_sonar['code_smells']))

        with col4:
            coverage = latest_sonar['coverage_overall']
            st.metric("Cobertura", f"{coverage:.1f}%")

        # Evolução da cobertura
        df_sonar['timestamp'] = pd.to_datetime(df_sonar['timestamp'])
        df_sonar_sorted = df_sonar.sort_values('timestamp')

        fig_coverage = px.line(
            df_sonar_sorted,
            x='timestamp',
            y='coverage_overall',
            title='Evolução da Cobertura de Testes',
            markers=True
        )
        fig_coverage.update_layout(height=300)
        st.plotly_chart(fig_coverage, use_container_width=True)

    st.markdown("---")

    # Tabela de tarefas recentes
    st.header("📝 Tarefas Recentes")

    df_recent = df_filtered[['title', 'responsavel', 'status', 'done', 'created_at']].head(20)
    df_recent.columns = ['Título', 'Responsável', 'Status', 'Concluída', 'Criada em']
    df_recent['Concluída'] = df_recent['Concluída'].map({True: '✅', False: '⏳'})
    df_recent['Criada em'] = pd.to_datetime(df_recent['Criada em']).dt.strftime('%d/%m/%Y %H:%M')

    st.dataframe(df_recent, use_container_width=True, hide_index=True)

except Exception as e:
    st.error(f"Erro ao carregar dados: {str(e)}")
    st.info("Verifique a conexão com o banco de dados.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        Dashboard de Análise de Funcionários - Eali © 2024
    </div>
    """,
    unsafe_allow_html=True
)
