# 🐳 Guia Completo de Deploy com Docker

> **Para quem é este guia?**
> Para qualquer pessoa que queira rodar o projeto em produção — mesmo sem experiência com Docker. Seguindo este guia passo a passo, você terá a API rodando em qualquer servidor Linux ou serviço de cloud em menos de 30 minutos.

---

## 📚 Índice

1. [O que é Docker e por que usamos?](#1-o-que-é-docker-e-por-que-usamos)
2. [Pré-requisitos](#2-pré-requisitos)
3. [Instalação do Docker](#3-instalação-do-docker)
4. [Estrutura dos arquivos Docker](#4-estrutura-dos-arquivos-docker)
5. [Configurando as variáveis de ambiente](#5-configurando-as-variáveis-de-ambiente)
6. [Rodando localmente com Docker](#6-rodando-localmente-com-docker)
7. [Deploy em produção (VPS / servidor Linux)](#7-deploy-em-produção-vps--servidor-linux)
8. [Deploy em cloud (Railway, Render)](#8-deploy-em-cloud-railway-render)
9. [Comandos úteis do dia a dia](#9-comandos-úteis-do-dia-a-dia)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. O que é Docker e por que usamos?

Imagine que o projeto é um carro. Sem Docker, cada servidor é como uma garagem diferente — pode ter ferramentas faltando, versões erradas de peças, ou o piso ser de material diferente. O carro pode não funcionar da mesma forma em cada garagem.

**Docker cria uma "garagem portátil"** (chamada de **container**) que vem com tudo que o carro precisa: motor, rodas, ferramentas. Você leva a garagem inteira e o carro sempre funciona do mesmo jeito, em qualquer lugar.

No nosso caso, o container inclui:
- Python 3.11
- Todas as bibliotecas Python do projeto
- As bibliotecas de sistema (`pango`, `cairo`) que o WeasyPrint precisa para gerar PDFs
- O Chromium para automação de vagas
- A própria API FastAPI

**Resultado:** funciona igual no seu Mac M1, em um servidor Ubuntu na AWS, ou em qualquer serviço de cloud.

---

## 2. Pré-requisitos

Antes de começar, você vai precisar de:

| Requisito | Para quê |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Rodar containers (inclui o Docker e o Docker Compose) |
| Git | Clonar o repositório |
| Um arquivo `.env` com suas credenciais | Configurar a API |

### Verificando se o Docker está instalado

Abra o terminal e digite:
```bash
docker --version
```

Se aparecer algo como `Docker version 28.x.x` — ✅ Docker instalado.

```bash
docker compose version
```

Se aparecer `Docker Compose version v2.x.x` — ✅ Docker Compose instalado.

---

## 3. Instalação do Docker

### macOS (M1/M2/M3 ou Intel)

1. Acesse [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
2. Clique em **"Download for Mac"** (escolha "Apple Chip" para M1/M2/M3)
3. Abra o arquivo `.dmg` baixado e arraste o Docker para a pasta Applications
4. Abra o Docker Desktop pela Launchpad ou Spotlight
5. Aguarde o ícone da baleia 🐳 aparecer na barra de menu — significa que o Docker está rodando

### Linux (Ubuntu / Debian)

```bash
# Instala o Docker automaticamente com o script oficial
curl -fsSL https://get.docker.com | sh

# Adiciona seu usuário ao grupo docker (evita precisar de sudo)
sudo usermod -aG docker $USER

# Reinicia a sessão para aplicar o grupo
newgrp docker

# Verifica
docker run hello-world
```

### Windows

1. Aceite o WSL2 (Windows Subsystem for Linux) durante a instalação
2. Baixe o Docker Desktop em [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
3. Durante a instalação, mantenha a opção "Use WSL 2" marcada
4. Reinicie o computador se solicitado

---

## 4. Estrutura dos arquivos Docker

Estes são os arquivos criados no projeto:

```
Jobs_Applier_AI_Agent_AIHawk/
├── Dockerfile              ← Receita para construir a imagem
├── docker-compose.yml      ← Configuração para rodar em produção
├── docker-compose.dev.yml  ← Configuração extra para desenvolvimento
├── .dockerignore           ← Arquivos ignorados no build (igual ao .gitignore)
└── requirements.api.txt    ← Dependências Python da API
```

### O que cada arquivo faz

#### `Dockerfile` — A receita da imagem

```dockerfile
# Stage 1: "Construtor" — instala todas as dependências Python
FROM python:3.11-slim AS builder
...
RUN pip install -r requirements.txt -r requirements.api.txt

# Stage 2: "Runtime" — imagem final de produção
FROM python:3.11-slim AS runtime
RUN apt-get install libpango-1.0-0 ...  # ← Libs para o WeasyPrint gerar PDF
COPY --from=builder /install /usr/local  # ← Copia pacotes do stage anterior
...
CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

> **Por que dois stages?** O stage de build precisa de ferramentas como `gcc` e `git` (para compilar algumas libs). A imagem final de produção **não precisa** dessas ferramentas, então as descartamos — a imagem fica menor e mais segura.

#### `docker-compose.yml` — Como executar em produção

```yaml
services:
  api:
    build: .                    # ← Constrói a partir do Dockerfile local
    image: aihawk-api:latest    # ← Nomeia a imagem gerada
    ports:
      - "8000:8000"             # ← Expõe a porta 8000 do container para o host
    env_file:
      - .env                    # ← Carrega variáveis do arquivo .env
    volumes:
      - ./data_folder:/app/data_folder  # ← Persiste dados fora do container
      - ./log:/app/...logs              # ← Logs acessíveis fora do container
    restart: unless-stopped     # ← Reinicia automaticamente se cair
```

> **O que são volumes?** São "pastas compartilhadas" entre o container e o seu servidor. Se o container for reiniciado, os arquivos nessas pastas **não são perdidos**.

---

## 5. Configurando as variáveis de ambiente

O arquivo `.env` guarda todas as credenciais e configurações. **Nunca faça commit deste arquivo no Git.**

### Passo a passo

1. Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

2. Abra o `.env` no seu editor favorito:
```bash
nano .env        # Linux/macOS (terminal)
notepad .env     # Windows
```

3. Preencha os valores:
```env
# Sua chave da OpenAI
OPENAI_API_KEY=sk-proj-...sua-chave-aqui...

# URL e chave do Supabase (acesse app.supabase.com → Project Settings → API)
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=eyJhbGci...sua-chave-aqui...

# Nível de log (DEBUG em dev, INFO em produção)
LOG_LEVEL=INFO
DEBUG=False
```

> **Como obter a chave da OpenAI?**
> Acesse [platform.openai.com/api-keys](https://platform.openai.com/api-keys) → "Create new secret key"

---

## 6. Rodando localmente com Docker

### Primeiro run (Build + Start)

Na pasta raiz do projeto, rode:

```bash
docker compose up --build
```

**O que acontece:**
1. 🔨 Docker lê o `Dockerfile` e constói a imagem (pode demorar 5-15 min na primeira vez)
2. 📦 Instala todas as dependências Python
3. 🚀 Inicia o servidor na porta 8000

Você verá logs parecidos com:
```
aihawk-api  | INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
aihawk-api  | INFO:     Application startup complete.
```

**Acesse a API:** abra `http://localhost:8000/docs` no navegador

### Rodando em background (sem travar o terminal)

```bash
docker compose up -d --build
```

> A flag `-d` significa "detached" (desacoplado) — o container roda em segundo plano.

### Parando o serviço

```bash
docker compose down
```

### Modo desenvolvimento (com hot-reload)

Para desenvolvimento, o servidor recarrega automaticamente quando você edita um arquivo:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

---

## 7. Deploy em produção (VPS / servidor Linux)

### Pré-requisitos no servidor

- Ubuntu 20.04 / 22.04 / Debian 11+ (recomendado)
- Pelo menos **2GB de RAM** e **10GB de disco**
- Docker e Docker Compose instalados (veja [seção 3](#3-instalação-do-docker))

### Passo a passo

**1. Conecte ao servidor via SSH:**
```bash
ssh usuario@ip-do-servidor
```

**2. Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/Jobs_Applier_AI_Agent_AIHawk.git
cd Jobs_Applier_AI_Agent_AIHawk
```

**3. Crie e preencha o arquivo de ambiente:**
```bash
cp .env.example .env
nano .env   # preencha as credenciais
```

**4. Inicie a API em produção:**
```bash
docker compose up -d --build
```

**5. Verifique se está rodando:**
```bash
docker compose ps
# Saída esperada:
# NAME          STATUS          PORTS
# aihawk-api    Up (healthy)    0.0.0.0:8000->8000/tcp
```

**6. Teste o health check:**
```bash
curl http://localhost:8000/health
# {"status":"ok","message":"Vaga Automática API is running smoothly."}
```

### Expondo na internet (com Nginx como proxy reverso)

Se quiser que a API seja acessível via domínio (`api.seudominio.com`):

```bash
# Instala o Nginx
sudo apt install nginx -y

# Cria a configuração do proxy
sudo tee /etc/nginx/sites-available/aihawk << 'EOF'
server {
    listen 80;
    server_name api.seudominio.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/aihawk /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

Para adicionar HTTPS (certificado SSL grátis):
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d api.seudominio.com
```

---

## 8. Deploy em cloud (Railway, Render)

Estas plataformas detectam o `Dockerfile` automaticamente e fazem o deploy sem precisar configurar servidores.

### Railway (recomendado para iniciantes)

1. Faça push do projeto para o GitHub:
   ```bash
   git add .
   git commit -m "feat: add Docker configuration"
   git push
   ```
   > ⚠️ **Certifique-se que `.env` está no `.gitignore` antes do push!**

2. Acesse [railway.app](https://railway.app) → faça login com o GitHub

3. Clique em **"New Project"** → **"Deploy from GitHub repo"**

4. Selecione o repositório `Jobs_Applier_AI_Agent_AIHawk`

5. Railway vai detectar o `Dockerfile` automaticamente e iniciar o build

6. Vá em **"Variables"** e adicione todas as variáveis do seu `.env`:
   - `OPENAI_API_KEY`
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - etc.

7. Clique em **"Deploy"** — em ~5 minutos sua API terá uma URL pública

### Render

1. Acesse [render.com](https://render.com) → **"New Web Service"**
2. Conecte ao GitHub e selecione o repositório
3. Em "Runtime", selecione **"Docker"**
4. Em "Environment Variables", adicione suas variáveis
5. Clique em **"Create Web Service"**

---

## 9. Comandos úteis do dia a dia

```bash
# Ver logs em tempo real
docker compose logs -f

# Ver logs das últimas 100 linhas
docker compose logs --tail=100

# Ver status dos containers
docker compose ps

# Reiniciar apenas a API
docker compose restart api

# Parar tudo e remover os containers
docker compose down

# Parar e remover containers E volumes (apaga dados persistentes!)
docker compose down -v

# Atualizar para nova versão do código (rebuild)
git pull
docker compose up -d --build

# Abrir um terminal dentro do container (para debug)
docker exec -it aihawk-api sh

# Ver uso de recursos (CPU, memória)
docker stats aihawk-api

# Ver tamanho da imagem
docker images aihawk-api
```

---

## 10. Troubleshooting

### ❌ "Cannot connect to the Docker daemon"

**Causa:** O Docker Desktop não está rodando.

**Solução:**
- macOS/Windows: Abra o Docker Desktop pela barra de menu/bandeja
- Linux: `sudo systemctl start docker`

---

### ❌ "Port 8000 already in use"

**Causa:** Algo já está usando a porta 8000 (pode ser o uvicorn rodando fora do Docker).

**Solução:**
```bash
# Encontra o processo usando a porta
lsof -i :8000

# Para o processo (substitua PID pelo número encontrado)
kill -9 PID

# Ou simplesmente use outra porta no docker-compose.yml:
# ports:
#   - "8080:8000"  ← muda 8000 para 8080 no host
```

---

### ❌ Container fica reiniciando ("Restarting")

**Diagnóstico:**
```bash
docker compose logs api
```

**Causas comuns:**

| Causa | Solução |
|---|---|
| Variável de ambiente faltando | Verifique o `.env` |
| `OPENAI_API_KEY` inválida | Confira no dashboard da OpenAI |
| Erro de sintaxe no código | Veja os logs completos |

---

### ❌ "No space left on device"

**Causa:** O disco está cheio — imagens Docker antigas acumulam espaço.

**Solução:**
```bash
# Remove imagens, containers e volumes não usados
docker system prune -af

# Ver quanto espaço o Docker está usando
docker system df
```

---

### ❌ Build muito lento na segunda vez

**Isso é normal** apenas na primeira vez. O Docker tem um sistema de cache — nas próximas builds, só o que mudou será reconstruído.

Se o cache não estiver sendo usado:
```bash
# Build sem cache (força reinstalar tudo - útil para depurar)
docker compose build --no-cache
```

---

### ✅ Como saber se tudo está funcionando?

Execute estes três comandos — todos devem retornar `✓`:

```bash
# 1. Container está rodando?
docker compose ps | grep "Up"
# ✓ NAME: aihawk-api  STATUS: Up (healthy)

# 2. API responde?
curl http://localhost:8000/health
# ✓ {"status":"ok"}

# 3. Swagger UI acessível?
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs
# ✓ 200
```

---

## 📞 Suporte

Se encontrou um problema não listado aqui:

1. Rode `docker compose logs api 2>&1 | tail -50` e copie a saída
2. Abra uma [issue no GitHub](https://github.com/feder-cr/Jobs_Applier_AI_Agent_AIHawk/issues) com os logs

---

*Guia gerado para o projeto Jobs Applier AI Agent AIHawk.*
