"""
Módulo auxiliar para criar mapas do Brasil
"""
import plotly.graph_objects as go

def criar_mapa_brasil(df_geo_detail):
    """
    Cria um mapa do Brasil com pontos vermelhos nas cidades

    Args:
        df_geo_detail: DataFrame com colunas ['Estado', 'Cidade', 'Quantidade']

    Returns:
        figura plotly
    """

    # Coordenadas aproximadas de cidades brasileiras (principais)
    cidades_coords = {
        # Bahia
        'Salvador': {'lat': -12.9714, 'lon': -38.5014, 'estado': 'BA'},
        'Camaçari': {'lat': -12.6975, 'lon': -38.3244, 'estado': 'BA'},
        'Camacari': {'lat': -12.6975, 'lon': -38.3244, 'estado': 'BA'},  # Variação sem cedilha
        'Feira de Santana': {'lat': -12.2664, 'lon': -38.9663, 'estado': 'BA'},
        'Lauro de Freitas': {'lat': -12.8944, 'lon': -38.3219, 'estado': 'BA'},
        'Lauro De Freitas': {'lat': -12.8944, 'lon': -38.3219, 'estado': 'BA'},  # Variação de capitalização
        # Sergipe
        'São Cristóvão': {'lat': -11.0147, 'lon': -37.2064, 'estado': 'SE'},
        'Sao Cristovao': {'lat': -11.0147, 'lon': -37.2064, 'estado': 'SE'},  # Variação sem acentos
        'São Cristovão': {'lat': -11.0147, 'lon': -37.2064, 'estado': 'SE'},  # Variação sem acento no ã
        # São Paulo
        'São Paulo': {'lat': -23.5505, 'lon': -46.6333, 'estado': 'SP'},
        'Campinas': {'lat': -22.9099, 'lon': -47.0626, 'estado': 'SP'},
        # Rio de Janeiro
        'Rio de Janeiro': {'lat': -22.9068, 'lon': -43.1729, 'estado': 'RJ'},
        # Minas Gerais
        'Belo Horizonte': {'lat': -19.9167, 'lon': -43.9345, 'estado': 'MG'},
        # Outras capitais
        'Brasília': {'lat': -15.7939, 'lon': -47.8828, 'estado': 'DF'},
        'Fortaleza': {'lat': -3.7319, 'lon': -38.5267, 'estado': 'CE'},
        'Recife': {'lat': -8.0476, 'lon': -34.8770, 'estado': 'PE'},
        'João Pessoa': {'lat': -7.1195, 'lon': -34.8450, 'estado': 'PB'},
        'Joao Pessoa': {'lat': -7.1195, 'lon': -34.8450, 'estado': 'PB'},  # Variação sem acento
        'Porto Alegre': {'lat': -30.0346, 'lon': -51.2177, 'estado': 'RS'},
        'Curitiba': {'lat': -25.4284, 'lon': -49.2733, 'estado': 'PR'},
        'Manaus': {'lat': -3.1190, 'lon': -60.0217, 'estado': 'AM'},
    }

    # Prepara dados dos pontos
    lats = []
    lons = []
    textos = []
    tamanhos = []

    for _, row in df_geo_detail.iterrows():
        cidade = row['Cidade']
        estado = row['Estado']
        quantidade = row['Quantidade']

        # Normalizar nome da cidade para comparação (remover espaços e capitalizar)
        if cidade:
            cidade_normalizada = cidade.strip().title()

            # Tentar encontrar coordenadas da cidade (case-insensitive)
            coord = None
            for cidade_key in cidades_coords:
                if cidade_key.lower() == cidade_normalizada.lower():
                    coord = cidades_coords[cidade_key]
                    break

            if coord:
                lats.append(coord['lat'])
                lons.append(coord['lon'])
                textos.append(f"{cidade_normalizada}/{estado}: {quantidade} cliente(s)")
                tamanhos.append(quantidade * 15 + 10)  # Tamanho proporcional mínimo 10

    # Se não encontrou nenhuma cidade, retornar figura vazia
    if not lats:
        fig = go.Figure()
        fig.update_layout(
            title='Mapa do Brasil - Aguardando dados de cidades',
            height=600,
            annotations=[{
                'text': 'Nenhuma cidade com coordenadas mapeadas encontrada.<br>Adicione clientes com cidade definida.',
                'xref': 'paper',
                'yref': 'paper',
                'showarrow': False,
                'font': {'size': 14}
            }]
        )
        return fig

    # Criar mapa com pontos vermelhos
    fig = go.Figure(data=go.Scattergeo(
        lon=lons,
        lat=lats,
        text=textos,
        mode='markers',
        hoverinfo='text',
        marker=dict(
            size=tamanhos,
            color='red',  # Pontos vermelhos
            line=dict(width=2, color='darkred'),
            opacity=0.8
        )
    ))

    fig.update_geos(
        scope='south america',
        showcountries=True,
        countrycolor="lightgray",
        showland=True,
        landcolor="#f0f0f0",
        showlakes=True,
        lakecolor="lightblue",
        bgcolor='white',
        center=dict(lat=-15, lon=-55),
        projection_scale=1.8,
    )

    fig.update_layout(
        title='Distribuição Geográfica de Clientes no Brasil',
        height=600,
        geo=dict(bgcolor='white'),
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor='white',
        plot_bgcolor='white'
    )

    return fig
