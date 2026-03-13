# 🚧 Componentes Pendentes, Mocados ou Parciais

Este documento serve como um roteiro técnico para as funcionalidades que ainda não estão 100% integradas ou operacionais no ambiente de produção da API.

---

## 1. Automação de Aplicação (Bot) 🤖

O motor de automação foi migrado, mas ainda não está "exposto" para uso externo via API.

- [ ] **Endpoint de Execução de Busca:** Falta criar uma rota que receba critérios de busca (cargo, localização) e dispare o motor de busca de vagas.
- [ ] **Endpoint de Aplicação em Massa:** Falta uma rota para processar uma lista de URLs de vagas e aplicar automaticamente usando o perfil do usuário.
- [ ] **Gestão de Sessão do Browser:** Atualmente, o Docker inicia o Chromium, mas não há lógica para reaproveitar sessões ou lidar com cookies/logins de forma persistente entre chamadas de API.
- [ ] **Integração com Self-Healing:** O endpoint `/self-heal-selector` existe, mas o bot de aplicação ainda não o chama automaticamente quando encontra um erro de seletor.

---

## 2. Integração com Supabase (Banco de Dados) 🗄️

Embora as variáveis de ambiente existam, a API ainda opera majoritariamente de forma "stateless" ou gravando em disco local.

- [ ] **Persistência de Usuários:** A API não consulta a tabela de usuários do Supabase para validar permissões ou buscar chaves de API salvas.
- [ ] **Storage de Currículos:** Os PDFs gerados são retornados diretamente na resposta. Falta integrar o **Supabase Storage** para salvar uma cópia histórica de cada currículo gerado.
- [ ] **Histórico de Aplicações:** Falta gravar o resultado de cada tentativa de aplicação (Sucesso/Erro/Log) na tabela `job_applications` do Supabase.
- [ ] **Sincronização de Perfil:** O `ProfileParser` gera um JSON, mas esse JSON não é automaticamente sincronizado com a tabela de perfis do usuário no banco de dados.

---

## 3. Segurança e Autenticação (Auth) 🔐

O sistema atual está em modo "Open API", o que é um risco crítico para produção.

- [ ] **Middleware de Autenticação:** Implementar um verificador de JWT (JSON Web Token) em todas as rotas `/v1/*` para garantir que apenas usuários logados no Supabase acessem a API.
- [ ] **Proteção de Chaves:** O sistema aceita `openai_api_key` no payload por conveniência, mas deveria priorizar buscar essa chave de forma segura no banco de dados do usuário (Vault).
- [ ] **Configuração de CORS:** Atualmente definido como `*`. Deve ser restrito apenas ao domínio do Dashboard Web e da Extensão do Chrome em produção.
- [ ] **Rate Limiting:** Não há limite de requisições por IP ou Usuário, o que pode levar a custos inesperados de API da OpenAI se abusado.

---

## 4. Gerenciamento de Logs e Erros 📝

Atualmente os logs são efêmeros ou salvos em arquivos `.log` dentro do container.

- [ ] **Logs Centralizados:** Migrar para um sistema onde erros críticos sejam reportados automaticamente para o Supabase ou uma ferramenta de observabilidade (ex: Sentry).
- [ ] **Interface de Debugging:** Falta um endpoint para o Dashboard recuperar os logs de uma aplicação específica que falhou para mostrar ao usuário final.

---

## 5. UI/UX do Motor de Geração (Otimização) 🎨

- [ ] **Preview em Tempo Real:** A API gera o PDF completo. Seria ideal ter uma rota que retorne apenas o HTML/JSON para preview rápido antes da conversão pesada para PDF.
- [ ] **Suporte a Múltiplos Idiomas:** O motor de prompts está focado em Inglês/Português, mas a seleção automática de idioma baseada na vaga ainda é parcial.

---

## Próximos Passos Recomendados

Para transformar este projeto em um SaaS real, a prioridade sugerida é:
1. **Segurança:** Implementar o Middleware de Auth do Supabase.
2. **Persistência:** Mudar o salvamento de arquivos locais para Supabase Database/Storage.
3. **Automação:** Expor o motor de aplicação via rotas assíncronas (usando BackgroundTasks do FastAPI).

---

*Documento gerado para auxiliar na priorização do backlog técnico do Jobs Applier AI Agent.*
