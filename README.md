# Dashboard Analytics - DynamusCRM

Dashboard avançado para visualização de dados do DynamusCRM (GoHighLevel).

## 📊 Funcionalidades

O dashboard inclui os seguintes gráficos e visualizações:

1. **📈 Métricas Principais** - Total de contatos, telefones, emails e endereços
2. **🏷️ Clientes por Tag** - Distribuição dos clientes pelas tags mais utilizadas
3. **💍 Clientes por Estado Civil** - Gráfico de pizza com distribuição por estado civil
4. **👶 Quantidade de Filhos** - Distribuição de clientes que possuem filhos
5. **💼 Clientes por Profissão** - Top 10 profissões mais comuns
6. **💰 Cliente por Renda Familiar** - Distribuição por faixas de renda
7. **☁️ Nuvem de Palavras** - Visualização das profissões mais comuns
8. **🗺️ Mapa com Endereço dos Clientes** - Distribuição geográfica por estado e cidade
9. **📉 Principais Motivos de Venda Perdida** *(em desenvolvimento - aguardando endpoint)*

## 🚀 Como Executar

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Instalação

1. Clone ou baixe este repositório

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure suas credenciais no arquivo `config.py`:
   - API_KEY
   - LOCATION_ID

### Executar o Dashboard

```bash
streamlit run dashboard.py
```

O dashboard será aberto automaticamente no seu navegador em `http://localhost:8501`

## 📁 Estrutura do Projeto

```
dashboard-eali/
├── dashboard.py          # Aplicação principal do dashboard
├── api_client.py         # Cliente para comunicação com a API
├── config.py             # Configurações e credenciais
├── requirements.txt      # Dependências do projeto
├── README.md            # Este arquivo
└── test_api.py          # Scripts de teste da API
```

## 🔧 Configuração

### config.py

Contém as configurações principais:
- Credenciais da API (API_KEY, LOCATION_ID)
- Mapeamento de campos customizados
- IDs dos pipelines

### Cache de Dados

Os dados são cacheados por 5 minutos para melhorar a performance. Use o botão "Recarregar Dados" na sidebar para forçar uma atualização.

## 📝 Campos Customizados Utilizados

O dashboard utiliza os seguintes campos customizados do CRM:

- **Renda Familiar** (`p2WBHYQgGgBkuflzsFSO`)
- **Possui Filhos** (`aRnTsQyZwDhTbD3hli2T`)
- **Profissão** (`fUFP4XaSgf2BCdjkvRUz`)
- **Estado Civil** (`NYKgefYGS6Fn1PQmlQ9i`)
- **Origem da Renda** (`URqgD2tlvPHJyrSXJ7hC`)

## 🌐 Deploy em Servidor

Para hospedar o dashboard em um servidor:

### Opção 1: Streamlit Cloud

1. Faça upload do projeto para um repositório GitHub
2. Acesse https://share.streamlit.io
3. Conecte seu repositório
4. Configure as variáveis de ambiente (API_KEY, LOCATION_ID)
5. Deploy!

### Opção 2: Servidor Linux (Ubuntu/Debian)

1. Instale Python e pip:
```bash
sudo apt update
sudo apt install python3 python3-pip
```

2. Clone o repositório e instale dependências:
```bash
git clone <seu-repositorio>
cd dashboard-eali
pip3 install -r requirements.txt
```

3. Execute com nohup para manter rodando em background:
```bash
nohup streamlit run dashboard.py --server.port 8501 --server.address 0.0.0.0 &
```

4. Configure um reverse proxy com Nginx (opcional, recomendado)

### Opção 3: Docker

1. Crie um `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

2. Build e execute:
```bash
docker build -t dashboard-dynamuscrm .
docker run -p 8501:8501 dashboard-dynamuscrm
```

## 🔒 Segurança

**IMPORTANTE**: Nunca commite o arquivo `config.py` com credenciais em repositórios públicos!

Considere usar variáveis de ambiente:
```python
import os
API_KEY = os.getenv('DYNAMUS_API_KEY')
LOCATION_ID = os.getenv('DYNAMUS_LOCATION_ID')
```

## 📞 Suporte

Para questões sobre a API do DynamusCRM, consulte a documentação oficial do GoHighLevel:
- https://marketplace.gohighlevel.com/docs/

## 📄 Licença

Este projeto é privado e proprietário.
