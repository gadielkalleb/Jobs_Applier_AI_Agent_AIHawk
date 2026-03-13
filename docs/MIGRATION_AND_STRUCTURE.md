# 🏗️ Migração e Estrutura do Projeto

Este documento detalha o processo de migração do projeto original **AIHawk** (baseado em CLI e bibliotecas locais) para a versão atual, estruturada como uma **API FastAPI modular**.

---

## 1. Contexto da Migração

O projeto original foi concebido como um assistente de aplicação de vagas via terminal (CLI). Para escalar e permitir a integração com interfaces web e extensões de navegador, o núcleo do sistema foi extraído e encapsulado em uma arquitetura de API moderna.

### Componente Original vs. Atual

| Funcionalidade | Projeto Original | Estrutura Atual (FastAPI) |
|---|---|---|
| **Lógica de Currículos** | `lib_resume_builder_AIHawk` | `apps/api/services/aihawk/libs/resume_and_cover_builder` |
| **Integração LLM** | Scripts dispersos | `apps/api/services/aihawk/libs/llm_manager.py` |
| **Interface Usuário** | CLI (Terminal) | Endpoints REST (FastAPI) |
| **Geração de PDF** | Selenium/Browser | WeasyPrint (Headless/Server-side) |
| **Persistência** | Arquivos Locais | Supabase (Database + Auth) |

---

## 2. Estrutura de Pastas Atual

O projeto segue um padrão modular para facilitar a manutenção e o deploy via Docker.

```text
Jobs_Applier_AI_Agent_AIHawk/
├── apps/
│   └── api/                    # 🚀 Núcleo da API FastAPI
│       ├── main.py             # Ponto de entrada da aplicação
│       ├── core/               # Configurações globais e segurança
│       ├── routes/             # Definição dos endpoints (v1)
│       │   ├── resume.py       # Rotas para geração e parsing de currículos
│       │   └── automation.py   # Rotas para automação de aplicações
│       ├── schemas/            # Modelos de dados (Pydantic models)
│       ├── services/           # Lógica de negócio (O motor AIHawk)
│       │   └── aihawk/         # Bibliotecas migradas e adaptadas
│       └── tests/              # Testes automatizados da API
├── data_folder/                # Dados de persistência local (volumes Docker)
├── docs/                       # Documentações do sistema
├── Dockerfile                  # Receita para containerização
└── requirements.api.txt        # Dependências específicas da camada de API
```

---

## 3. Mudanças Chave na Engenharia

### 3.1. Abstração de Dependências
As bibliotecas originais do AIHawk foram integradas como "serviços internos". Isso permite que a API utilize a inteligência existente sem depender da interface original de terminal.

### 3.2. Troca do Motor de PDF
Anteriormente, o sistema dependia do Selenium e de um Chrome real para "imprimir" o currículo em PDF. Na migração para produção:
- Substituímos por **WeasyPrint**.
- **Vantagem:** Muito mais leve, consome menos memória no servidor e é totalmente portável via Docker (sem necessidade de gerenciar versões de Chrome/Driver no host).

### 3.3. Parsing Inteligente (ProfileParser)
Criamos a classe `ProfileParser` para lidar com a entrada de dados de múltiplas fontes:
- **PDF para JSON:** O sistema lê um currículo antigo e usa LLM para estruturar os dados.
- **LinkedIn para JSON:** Recebe dados brutos da extensão do Chrome e mapeia para o schema do AIHawk.

### 3.4. Dockerização para Produção
Toda a complexidade de bibliotecas de sistema (`pango`, `cairo`, `libgobject`) foi encapsulada no **Dockerfile**, garantindo que o sistema rode em qualquer nuvem exatamente como roda localmente.

---

## 4. Fluxo de Execução Atual

1. **Entrada de Dados:** O cliente (Web App ou Extension) envia dados via JSON ou PDF.
2. **Normalização:** A camada de `schemas` valida e o `ProfileParser` estrutura as informações.
3. **Tailoring (IA):** O `ResumeGenerator` processa os dados contra uma Job Description usando OpenAI/Anthropic.
4. **Output:** O sistema renderiza HTML dinâmico e converte para PDF via WeasyPrint em milissegundos.

---

*Documento gerado para documentar a evolução técnica do Jobs Applier AI Agent AIHawk.*
