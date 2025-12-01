"""
Configurações da API do DynamusCRM
ATENÇÃO: Renomeie este arquivo para config.py e preencha com suas credenciais
"""

# Credenciais da API
API_KEY = "sua-chave-api-aqui"
LOCATION_ID = "seu-location-id-aqui"
BASE_URL = "https://services.leadconnectorhq.com"

# Headers padrão
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Version": "2021-07-28"
}

# Mapeamento de campos customizados
CUSTOM_FIELDS = {
    'RENDA_FAMILIAR': 'p2WBHYQgGgBkuflzsFSO',
    'POSSUI_FILHOS': 'aRnTsQyZwDhTbD3hli2T',
    'PROFISSAO': 'fUFP4XaSgf2BCdjkvRUz',
    'ESTADO_CIVIL': 'NYKgefYGS6Fn1PQmlQ9i',
    'ORIGEM_RENDA': 'URqgD2tlvPHJyrSXJ7hC',
    'GENERO': 'Fu9psg1rLsgFUL98sBy9',
    'CPF': '85vEeOsbvclO0tRsLUof',
    'REGIME_CASAMENTO': 'PonzR8NrvKV6gYFO9nAS',
}

# IDs dos pipelines
PIPELINE_IDS = {
    'PRE_ATENDIMENTO': '1SmHhhmBAwRXIh3f21Ps',
    'CORRETOR': 'okqNcj7Q2IJuNn4NzHRS',
    'ANALISE_CREDITO': 'IcabUOlmJjUFrBtlgP6t',
    'BASE_GERAL': '1KWZXaZSJilJAdjdIaGs',
    'ALMA_VENDAS': 'Nt73ciIrY5Qfd4PrFpz0',
    'BORA_VENDER': 'oIpgiYPaPXdndxKPUISV',
}

# ID do estágio "Venda Perdida"
VENDA_PERDIDA_STAGE_IDS = [
    'eb9d5a39-f65c-4668-8d7d-e71275c7008a',  # Pipeline Corretor
    '7e7179ec-d8bc-4a3b-8a61-fe686857f4fe',  # Pipeline Alma de Vendas
]
