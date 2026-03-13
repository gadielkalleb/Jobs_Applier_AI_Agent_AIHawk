# 📖 Guia de Operações e Referência da API

Este guia descreve como utilizar a API do **Jobs Applier AI Agent** para automatizar a geração de currículos e facilitar a aplicação em vagas.

---

## 🚀 Como o Sistema Funciona

O fluxo principal é dividido em três etapas:
1. **Ingestão:** Extração de dados de perfis (PDF ou LinkedIn).
2. **Refinamento:** Ajuste do currículo para uma vaga específica (Tailoring).
3. **Geração:** Criação do PDF otimizado para ATS (Applicant Tracking Systems).

---

## 🛠️ Referência de Endpoints

A API roda por padrão em `http://localhost:8000`. O Swagger UI completo está disponível em `/docs`.

### 1. Sistema e Saúde
- **`GET /health`**
    - **Descrição:** Verifica se a API está online e respondendo.
    - **Resposta:** `{"status": "ok", "message": "..."}`

### 2. Ingestão de Perfil (Parsing)
- **`POST /v1/parse-resume-pdf`**
    - **Descrição:** Recebe um arquivo PDF de currículo antigo e retorna os dados estruturados em JSON.
    - **Request:** `multipart/form-data` (campo `file`).
    - **Uso:** Onboarding de novos usuários.

- **`POST /v1/parse-linkedin-profile`**
    - **Descrição:** Recebe dados brutos do LinkedIn (JSON/DOM) enviados pela extensão do Chrome.
    - **Body:**
        ```json
        {
          "raw_profile_data": { ... },
          "openai_api_key": "opcional-sk-..."
        }
        ```

### 3. Geração de Currículo
- **`POST /v1/generate-resume`**
    - **Descrição:** O motor principal. Gera um PDF customizado.
    - **Body (`ResumeGenerationRequest`):**
        ```json
        {
          "resume_data": { ... },        // JSON estruturado do perfil
          "style_name": "style_1",       // Nome do template (ex: style_1, style_2)
          "job_description": "...",      // Texto da vaga para otimização (opcional)
          "openai_api_key": "sk-..."     // Se omitido, usa a do servidor (.env)
        }
        ```
    - **Resposta:** Arquivo binário (PDF).

### 4. Automação e Self-Healing
- **`POST /v1/automation/self-heal-selector`**
    - **Descrição:** Ajuda a extensão do Chrome a se recuperar quando um site de vagas muda o layout. O LLM analisa o HTML e sugere um novo seletor CSS.
    - **Body:**
        ```json
        {
          "page_url": "https://linkedin.com/jobs/...",
          "failed_selector_name": "Easy Apply Button",
          "html_snippet": "<div>...</div>"
        }
        ```

---

## ⚙️ Configurações (Ambiente)

O comportamento da API é controlado pelo arquivo `.env`:

| Chave | Descrição | Valor Padrão |
|---|---|---|
| `DEBUG` | Habilita logs detalhados e auto-reload | `True` em dev |
| `OPENAI_API_KEY` | Chave mestra para processamento IA | Obrigatório |
| `LOG_LEVEL` | Nível de log (DEBUG, INFO, ERROR) | `DEBUG` |
| `LLM_MODEL` | Modelo usado para as análises | `gpt-4o` |

---

## 🐳 Operação via Docker

### Rodando em Produção
```bash
docker compose up -d
```

### Logs do Sistema
Para ver o que está acontecendo "por debaixo do capô":
```bash
docker compose logs -f api
```

---

*Documentação técnica automatizada para o projeto Jobs Applier AI Agent AIHawk.*
