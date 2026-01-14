# 🎫 Sistema de Gerenciamento de Eventos

Um sistema completo para gerenciamento de inscrições em eventos, desenvolvido em Python com Django, que permite o cadastro de participantes, geração automática de ingressos e envio de confirmações por e-mail de forma assíncrona.

### 🎯 Funcionalidades Principais

- **Inscrição Online**: Formulário simples e intuitivo para cadastro de participantes
- **Validação de Dados**: Verificação automática de campos obrigatórios e duplicidade de e-mails
- **Geração Automática de Ingressos**: Criação de ingressos personalizados com informações do participante
- **Envio Assíncrono de E-mails**: Processamento em background para envio de confirmações e ingressos
- **Página de Confirmação**: Feedback imediato ao usuário após a inscrição

## 🛠️ Tecnologias Utilizadas

- **Python 3.14.2**
- **Django 6.0.1**: Framework web.
- **Celery 5.6.2**: Processamento assíncrono de tarefas
- **Redis 7.1.0**: Broker de mensagens para Celery
- **Pillow 12.1.0**: Geração e manipulação de imagens (ingressos)
- **python-decouple**: Gerenciamento de variáveis de ambiente

## 📦 Instalação

### Pré-requisitos

- Python 3.14.2 ou superior
- pip (gerenciador de pacotes Python)
- Redis Server

### Passo 1: Clone o repositório

```bash
git clone https://github.com/andreLopes41/Evento-Web
cd Evento-Web
```

### Passo 2: Crie e ative um ambiente virtual

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Passo 3: Instale as dependências

```bash
pip install -r requirements.txt
```

### Passo 4: Instale e configure o Redis

#### Windows

```bash
# No WSL (Windows Subsystem for Linux)
sudo apt update
sudo apt install redis-server
redis-server
```

#### Linux

```bash
sudo apt update
sudo apt install redis
sudo systemctl start redis
```

#### MacOS

```bash
brew install redis
brew services start redis
```

### Passo 5: Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=
EMAIL_PORT=
EMAIL_HOST=
```

 💡 **Nota:** Para Gmail, é necessário criar uma [Senha de App](https://support.google.com/accounts/answer/185833) ao invés de usar a senha normal.

 ### Passo 6: Alterando o E-mail no `settings.py` 

 ```python
 DEFAULT_FROM_EMAIL = ''  # Adicione o endereço do seu E-mail
```

### Passo 7: Crie o arquivo do Banco de Dados

```bash
touch db.sqlite3
```

### Passo 8: Execute as migrações

```bash
python3 manage.py migrate
```

### Passo 9: Crie o diretório de mídia

**Windows:**
```bash
mkdir media\ingressos
```


**Linux/Mac:**
```bash
mkdir -p media/ingressos
```

## 🚀 Como Executar

O sistema requer **dois processos** rodando simultaneamente:

### 1. Servidor Django

```bash
python3 manage.py runserver
```

O servidor estará disponível em: `http://127.0.0.1:8000`

### 2. Worker Celery

```bash
celery -A core worker --loglevel=INFO
```

### 3. Painel Administrativo

Para acessar o painel administrativo do Django:

```bash
python3 manage.py createsuperuser
```

Depois acesse: `http://127.0.0.1:8000/admin`

## 🎯 Estrutura do Projeto

```
Evento-Web/
├── core/                                   # Core do projeto
│   ├── __init__.py
│   ├── asgi.py
│   ├── celery.py                           # Configurações do Celery
│   ├── settings.py                         # Configurações do projeto
│   ├── urls.py                             # URLs principais
│   └── wsgi.py
├── eventos/                                # App de eventos
│   ├── migrations/                         # Migrações do banco de dados
│   ├── templates/                          # Templates HTML
│   │   ├── inscricao.html                  
│   │   ├── obrigado.html                   
│   │   └── email_ingresso_confirmado.html  
│   ├── models.py                           # Modelos do Projeto
│   ├── views.py                            # Controladores do Projeto
│   └── urls.py                             # URLs do app eventos
├── enums/                                  # Enumerados
│   └── enum_meses.py                       
├── templates/                              # Templates base
│   ├── base.html
│   └── static/                             # Arquivos estáticos
│       └── images/
│           ├── ingresso.png
│           ├── logo.svg
│           └── favicon.ico
├── fonts/                                 # Fontes do Projeto
│   ├── OpenSans-Bold.ttf
│   └── OpenSans-Semibold.ttf
├── media/                                 # Arquivos de mídia
│   └── ingressos/         
├── manage.py              
├── requirements.txt                       # Dependências do projeto
└── README.md                              # Documentação
```

## 📄 Páginas do Sistema

### 📝 Página de Inscrição (`/eventos/inscricao/`)

A página de inscrição é a interface principal do sistema, onde os usuários preenchem seus dados para se cadastrarem no evento.

**Funcionalidades:**
- Formulário com campos de nome e e-mail
- Validação de campos obrigatórios
- Verificação de duplicidade de e-mail
- Design responsivo
- Mensagens informativas

**Fluxo:**
1. Usuário preenche nome e e-mail
2. Sistema valida os dados
3. Verifica se o e-mail já está cadastrado
4. Salva o usuário no banco de dados
5. Dispara tarefa assíncrona para envio de e-mail
6. Redireciona para página de agradecimento

### ✅ Página de Obrigado (`/eventos/obrigado/`)

Página de confirmação exibida imediatamente após a inscrição bem-sucedida.

**Funcionalidades:**
- Mensagem de confirmação personalizada com o primeiro nome do usuário
- Informações sobre o envio do e-mail
- Link para retornar à página de inscrição

**Características:**
- Exibe o primeiro nome do participante
- Orienta sobre algumas verificações

## 🎟️ Geração de Ingressos

O sistema gera automaticamente ingressos personalizados em formato PNG para cada participante inscrito.

### Processo de Geração

1. **Base de Imagem**: Utiliza uma imagem base (`ingresso.png`) como template
2. **Personalização**: Adiciona dinamicamente:
   - **Nome do participante**: Primeiro e último nome (se houver)
   - **ID único**: Número de identificação do participante
   - **Data do evento**: Data gerada automaticamente.
3. **Fontes Customizadas**: Utiliza fontes OpenSans (Bold e Semibold)
4. **Salvamento**: Armazena em `media/ingressos/ingresso_00{id}.png`

### Características Técnicas

- **Biblioteca**: Pillow (PIL) para manipulação de imagens
- **Formato**: PNG com transparência
- **Coordenadas Dinâmicas**: Posicionamento adaptativo baseado no tamanho do ID
- **Data Automática**: Calculada usando `relativedelta`

### Função Principal

```python
def gerar_ingresso_evento(id_usuario: int, data_evento: dict):
    # Carrega imagem base
    # Adiciona nome do usuário
    # Adiciona ID
    # Adiciona data do evento
    # Salva arquivo PNG
```

## 📧 Envio de E-mails

O sistema utiliza processamento assíncrono para envio de e-mails, garantindo resposta rápida ao usuário.

### Configuração

O envio de e-mails é configurado através de variáveis de ambiente no arquivo `.env`:

- `EMAIL_HOST_USER`: E-mail remetente
- `EMAIL_HOST_PASSWORD`: Senha ou senha de app
- `EMAIL_USE_TLS`: Habilitar TLS (True/False)
- `EMAIL_PORT`: Porta do servidor (geralmente 587 para TLS)
- `EMAIL_HOST`: Servidor SMTP

### Processo Assíncrono

1. **Tarefa Celery**: A função `envia_email` é decorada com `@shared_task()`
2. **Processamento em Background**: Executada pelo worker Celery
3. **Geração do Ingresso**: Cria a imagem do ingresso antes do envio
4. **Template HTML**: Utiliza template Django para corpo do e-mail
5. **Anexo**: Anexa o ingresso gerado ao e-mail
6. **Envio**: Envia e-mail com conteúdo HTML e o anexo

### Conteúdo do E-mail

O e-mail enviado contém:

- **Saudação personalizada**: Primeiro nome do participante
- **Data do evento**: Informação gerada automaticamente
- **Cronograma**: Horários das atividades do evento
- **Conteúdo programático**: Lista de tópicos abordados
- **Ingresso em anexo**: Arquivo PNG do ingresso personalizado
- **Bônus**: Links para aulas introdutórias

### Função Principal

```python
@shared_task()
def envia_email(id_usuario: int):
    # Gera data do evento
    # Gera ingresso personalizado
    # Renderiza template HTML
    # Envia e-mail com anexo
```

## 🔒 Regras de Negócio

1. **Validação de Inscrição**
   - Nome e e-mail são obrigatórios
   - E-mail deve ser único (não permite duplicatas)
   - Validação de formato de e-mail

2. **Geração de Ingressos**
   - Cada participante recebe um ingresso único
   - ID do ingresso corresponde ao ID do usuário
   - Data do evento é calculada automaticamente (2 semanas após inscrição)

3. **Envio de E-mails**
   - E-mail enviado apenas após inscrição bem-sucedida
   - Processamento assíncrono para não bloquear a resposta
   - Ingresso sempre anexado ao e-mail

## 📊 Banco de Dados

- **SGBD**: SQLite3
- **Model Principal**: `Usuario`
  - `nome`: CharField (máx. 50 caracteres)
  - `email`: EmailField (máx. 80 caracteres)

## 🔍 Funcionalidades Técnicas

### Validação de Inscrição
```python
def valida_inscricao(request):
    # Valida campos obrigatórios
    # Verifica duplicidade de e-mail
    # Salva usuário
    # Dispara tarefa assíncrona
    # Redireciona para página de agradecimento
```

### Geração de Data do Evento
```python
def gerar_data_evento():
    # Gera a data do evento
    # Retorna dicionário formatado
    # Utiliza enum de meses para formatação
```

## 🖼️ Interface do Sistema

### Página de Inscrição
![Página de Inscrição](screenshots/pagina_inscricao.png)

### Página de Obrigado
![Página de Obrigado](screenshots/pagina_obrigado.png)

### Área Administrativa
![Área Administrativa](screenshots/area_administrativa.png)

### Exemplo de Ingresso
![Exemplo de Ingresso](screenshots/exemplo_ingresso.png)
