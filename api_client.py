"""
Cliente para interagir com a API do DynamusCRM
"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import streamlit as st
from typing import List, Dict, Any
import config

# Configurar sessão com retry automático
def criar_sessao_com_retry():
    """
    Cria uma sessão HTTP com retry automático e timeout aumentado
    para lidar com conexões lentas e problemas de DNS intermitentes
    """
    session = requests.Session()

    # Configurar retry: 5 tentativas com backoff exponencial
    retry_strategy = Retry(
        total=5,  # Total de tentativas
        backoff_factor=2,  # Tempo entre tentativas: 2, 4, 8, 16, 32 segundos
        status_forcelist=[429, 500, 502, 503, 504],  # Status codes para retry
        allowed_methods=["HEAD", "GET", "OPTIONS", "POST"],  # Métodos permitidos
        raise_on_status=False  # Não levanta exceção nos status codes
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    return session

# Criar sessão global
_session = criar_sessao_com_retry()

@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_all_contacts() -> List[Dict[str, Any]]:
    """
    Busca todos os contatos do CRM
    """
    all_contacts = []
    params = {
        "locationId": config.LOCATION_ID,
        "limit": 100
    }

    url = f"{config.BASE_URL}/contacts"

    while True:
        try:
            response = _session.get(
                url,
                headers=config.HEADERS,
                params=params,
                timeout=60
            )

            if response.status_code == 200:
                data = response.json()
                contacts = data.get('contacts', [])
                all_contacts.extend(contacts)

                # Verifica se tem próxima página
                meta = data.get('meta', {})
                next_page_url = meta.get('nextPageUrl')

                if not next_page_url:
                    break

                # Atualiza URL para próxima página
                url = next_page_url
                params = {}  # URL já tem os parâmetros

            else:
                st.error(f"Erro ao buscar contatos: {response.status_code}")
                break

        except Exception as e:
            st.error(f"Erro na requisição: {str(e)}")
            break

    return all_contacts


@st.cache_data(ttl=300)
def get_pipelines() -> List[Dict[str, Any]]:
    """
    Busca todos os pipelines (funis de venda)
    """
    try:
        url = f"{config.BASE_URL}/opportunities/pipelines"
        params = {"locationId": config.LOCATION_ID}

        response = _session.get(
            url,
            headers=config.HEADERS,
            params=params,
            timeout=60
        )

        if response.status_code == 200:
            data = response.json()
            return data.get('pipelines', [])
        else:
            st.error(f"Erro ao buscar pipelines: {response.status_code}")
            return []

    except Exception as e:
        st.error(f"Erro na requisição: {str(e)}")
        return []


@st.cache_data(ttl=300)
def get_opportunities(pipeline_id: str = None, status: str = None) -> List[Dict[str, Any]]:
    """
    Busca oportunidades (vendas) com paginação para garantir que todas sejam retornadas

    Args:
        pipeline_id: Filtro por pipeline específico (opcional)
        status: Filtro por status: 'open', 'won', 'lost' (opcional)

    Returns:
        Lista de oportunidades
    """
    all_opportunities = []
    try:
        url = f"{config.BASE_URL}/opportunities/search"
        params = {"location_id": config.LOCATION_ID, "limit": 100}

        # Loop de paginação
        while True:
            response = _session.get(
                url,
                headers=config.HEADERS,
                params=params,
                timeout=60
            )

            if response.status_code == 200:
                data = response.json()
                opportunities = data.get('opportunities', [])
                all_opportunities.extend(opportunities)

                # Verificar se há próxima página
                meta = data.get('meta', {})
                next_page_url = meta.get('nextPageUrl')

                if not next_page_url:
                    break

                # Atualizar URL para próxima página
                url = next_page_url
                params = {}  # URL já tem os parâmetros
            else:
                st.error(f"Erro ao buscar oportunidades: {response.status_code}")
                break

        # Aplica filtros
        if pipeline_id:
            all_opportunities = [o for o in all_opportunities if o.get('pipelineId') == pipeline_id]

        if status:
            all_opportunities = [o for o in all_opportunities if o.get('status') == status]

        return all_opportunities

    except Exception as e:
        st.error(f"Erro na requisição de oportunidades: {str(e)}")
        return []


def get_lost_opportunities() -> List[Dict[str, Any]]:
    """
    Busca especificamente oportunidades perdidas (vendas perdidas)
    """
    all_opportunities = get_opportunities()

    # Filtra vendas perdidas
    lost_opportunities = []

    for opp in all_opportunities:
        status = opp.get('status')
        stage_id = opp.get('pipelineStageId')

        # Venda perdida pelo status ou pelo estágio
        if status == 'lost' or stage_id in config.VENDA_PERDIDA_STAGE_IDS:
            lost_opportunities.append(opp)

    return lost_opportunities


def get_custom_field_value(contact: Dict, field_id: str) -> Any:
    """
    Extrai o valor de um campo customizado do contato
    """
    custom_fields = contact.get('customFields', [])

    for field in custom_fields:
        if field.get('id') == field_id:
            return field.get('value')

    return None


@st.cache_data(ttl=300)
def get_loss_reasons() -> Dict[str, str]:
    """
    Busca os motivos de perda (loss reasons) da API
    Retorna um dicionário mapeando ID -> Nome do motivo
    """
    try:
        url = f"{config.BASE_URL}/opportunities/pipelines"
        params = {"locationId": config.LOCATION_ID}

        response = _session.get(
            url,
            headers=config.HEADERS,
            params=params,
            timeout=60
        )

        if response.status_code == 200:
            data = response.json()
            pipelines = data.get('pipelines', [])

            # Criar mapeamento de ID -> Nome para stages de "Venda Perdida"
            loss_reasons_map = {}
            for pipeline in pipelines:
                for stage in pipeline.get('stages', []):
                    stage_id = stage.get('id')
                    stage_name = stage.get('name')
                    if stage_id and stage_name:
                        loss_reasons_map[stage_id] = stage_name

            return loss_reasons_map
        else:
            st.error(f"Erro ao buscar motivos de perda: {response.status_code}")
            return {}

    except Exception as e:
        st.error(f"Erro na requisição de motivos de perda: {str(e)}")
        return {}


@st.cache_data(ttl=300)
def get_users() -> Dict[str, str]:
    """
    Busca os usuários (corretores) da API
    Retorna um dicionário mapeando ID -> Nome do usuário
    """
    try:
        url = f"{config.BASE_URL}/users/"
        params = {"locationId": config.LOCATION_ID}

        response = _session.get(
            url,
            headers=config.HEADERS,
            params=params,
            timeout=60
        )

        if response.status_code == 200:
            data = response.json()
            users = data.get('users', [])

            # Criar mapeamento de ID -> Nome
            users_map = {}
            for user in users:
                user_id = user.get('id')
                user_name = user.get('name') or user.get('firstName', '') + ' ' + user.get('lastName', '')
                if user_id and user_name:
                    users_map[user_id] = user_name.strip()

            return users_map
        else:
            # Tentar endpoint alternativo
            url = f"{config.BASE_URL}/locations/{config.LOCATION_ID}/users"
            response = _session.get(
                url,
                headers=config.HEADERS,
                timeout=60
            )

            if response.status_code == 200:
                data = response.json()
                users = data.get('users', [])

                users_map = {}
                for user in users:
                    user_id = user.get('id')
                    user_name = user.get('name') or user.get('firstName', '') + ' ' + user.get('lastName', '')
                    if user_id and user_name:
                        users_map[user_id] = user_name.strip()

                return users_map
            else:
                st.warning(f"Não foi possível carregar informações dos corretores")
                return {}

    except Exception as e:
        st.warning(f"Aviso: Não foi possível carregar informações dos corretores")
        return {}


def extract_contact_data(contact: Dict) -> Dict[str, Any]:
    """
    Extrai dados relevantes de um contato para análise
    """
    return {
        'id': contact.get('id'),
        'nome': contact.get('contactName'),
        'email': contact.get('email'),
        'telefone': contact.get('phone'),
        'cidade': contact.get('city'),
        'estado': contact.get('state'),
        'endereco': contact.get('address1'),
        'tags': contact.get('tags', []),
        'data_adicao': contact.get('dateAdded'),
        'tipo': contact.get('type'),

        # Campos customizados
        'renda_familiar': get_custom_field_value(contact, config.CUSTOM_FIELDS['RENDA_FAMILIAR']),
        'possui_filhos': get_custom_field_value(contact, config.CUSTOM_FIELDS['POSSUI_FILHOS']),
        'profissao': get_custom_field_value(contact, config.CUSTOM_FIELDS['PROFISSAO']),
        'estado_civil': get_custom_field_value(contact, config.CUSTOM_FIELDS['ESTADO_CIVIL']),
        'origem_renda': get_custom_field_value(contact, config.CUSTOM_FIELDS['ORIGEM_RENDA']),
        'genero': get_custom_field_value(contact, config.CUSTOM_FIELDS['GENERO']),
    }
