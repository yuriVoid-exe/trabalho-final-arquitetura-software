# 📋 Levantamento de Requisitos e Plano de Evolução Arquitetural — IFNMG Campus Janaúba

> Documento de engenharia de requisitos aplicado ao **SGEA (Sistema de Gerenciamento de Eventos Acadêmicos)**, elaborado a partir de entrevista estruturada com a gestão do **IFNMG — Campus Janaúba**.

---

## 1. Dados da Coleta (Entrevista Estruturada)

* **Instituição:** Instituto Federal do Norte de Minas Gerais (IFNMG) — Campus Janaúba
* **Setor Entrevistado:** Direção de Administração e Planejamento
* **Instrumento:** Formulário estruturado (18 questões divididas em 4 blocos: Acesso/RBAC, Eventos/Certificados, Comunicação/Relatórios e Qualidade/Infraestrutura)
* **Data da Coleta:** 09/12/2026

### Contexto Institucional Levantado
O IFNMG Campus Janaúba atende majoritariamente adolescentes do **Ensino Médio Integrado ao Técnico** (Agropecuária, Informática e Vigilância em Saúde) e jovens/adultos de cursos de qualificação, recebendo diariamente estudantes de cidades vizinhas por meio de transporte escolar. O calendário anual integra atividades internas e eventos abertos à comunidade e escolas municipais/estaduais, incluindo a **Semana Integrada do Conhecimento**, **Seminário de Iniciação Científica (SIC)**, **Mostras Técnicas**, **Eventos Culturais**, **Jogos Interclasses / JIFENMG** e ações de **Extensão** em espaços externos (Sindicato Rural, Biblioteca Municipal e associações rurais).

---

## 2. Síntese das Respostas Coletadas

| Bloco | Pergunta | Resposta Obtida | Impacto Arquitetural |
| :--- | :--- | :--- | :--- |
| **1. Público / RBAC** | **P1.** Inscrição de escolas visitantes e comunidade rural | Inscrição **em grupo** feita pelo professor/responsável da escola visitante | Evoluir `registrations_service` para suportar lote/grupo escolar |
| **1. Público / RBAC** | **P2.** Restrição para menores e deslocamento de ônibus escolar | Exige **aviso claro de local e horário com antecedência** | Destacar local/horário na UI e garantir notificações prévias |
| **1. Público / RBAC** | **P3.** Quem cria e organiza os eventos | **Professores/Coordenadores** e **Estudantes/Grêmio/Comissões** | Validado pelo papel `ORGANIZER` no `auth_service` |
| **1. Público / RBAC** | **P4.** Quem aprova oficialmente os eventos | **Direção Geral/Ensino**, **Pesquisa (SIC)** e **Extensão/Cultura/Esportes** | Validado pelo papel `ADMIN` e fluxo `PENDING → APPROVED` |
| **2. Eventos / Regras** | **P5.** Inscrições em megaeventos (Semana Integrada) | Inscrição única no **evento geral + inscrições separadas** em subatividades | Evoluir `events_service` com vínculo `parent_event_id` |
| **2. Eventos / Regras** | **P6.** Bloqueio de choque de horários | **Depende do tipo** (apenas em **minicursos com vagas limitadas**) | Regra de validação condicional no `orchestrator` |
| **2. Eventos / Regras** | **P7.** Outras modalidades prioritárias | **Eventos Esportivos** (Jogos Interclasses e seletivas do JIFENMG — equipe/individual) | Adicionar categoria `SPORTS` e suporte a equipes |
| **2. Eventos / Regras** | **P8.** Tratamento de vaga cancelada em evento lotado | **A coordenação faz o remanejamento manual** | Adicionar flag `auto_reopen_seat` no `events_service` |
| **2. Eventos / Regras** | **P9.** Registro de presença em eventos grandes | **Uso de aplicativo via celular** | Otimizar fluxo de presença mobile-first no `frontend` |
| **2. Eventos / Regras** | **P10.** Regras para emissão de certificados | Nem todo evento gera; exige **presença mínima** e **carga horária específica** | Adicionar `issues_certificate` e `workload_hours` |
| **3. Comunicação** | **P11.** Canais eficazes para avisos aos alunos | **Desconheço** (canal ainda a ser definido junto ao setor discente) | Manter `notification_service` desacoplado por adaptadores (Strategy) |
| **3. Comunicação** | **P12.** Indicadores para relatórios de gestão | **Número de participantes, número de eventos, população atendida** | Expandir `/api/v1/reports/summary` com métrica de público atendido |
| **4. Qualidade (RNF)** | **P13.** Pico de acessos simultâneos na abertura | **Entre 50 e 200 pessoas ao mesmo tempo** | Validado por FastAPI assíncrono + gRPC + `ReserveSeat` atômico |
| **4. Qualidade (RNF)** | **P14.** Estabilidade da internet em ginásio/pátio/extensão | **Nível 3 de 5** (moderada/intermitente) | Validado por Protobuf binário e payloads leves na borda |
| **4. Qualidade (RNF)** | **P15.** Dispositivo mais usado por alunos e organizadores | **Principalmente celular (smartphone)** | Responsividade mobile-first e `@st.fragment` no Streamlit |
| **4. Qualidade (RNF)** | **P16.** Código/QR Code de autenticidade em certificados | **Desejável**, mas não obrigatório | Código `SGEA-XXXXXXXX` já existente + rota pública de verificação |
| **4. Qualidade (RNF)** | **P17.** Cuidados de LGPD com menores e visitantes | **Divulgação apenas do nome** | Ocultar e-mail/dados pessoais em listagens públicas e de presença |
| **4. Qualidade (RNF)** | **P18.** Reuso por outros sistemas/setores (SUAP, Extensão) | **Sim, muito útil integrar com login institucional / outros setores** | Validação plena da camada corporativa **SOA** (`auth` + `notification`) |

---

## 3. Especificação de Requisitos Elicitados

### 3.1 Requisitos Funcionais (RF)

| ID | Requisito Funcional | Prioridade | Rastreabilidade Arquitetural | Status |
| :--- | :--- | :---: | :--- | :--- |
| **RF-01** | Permitir criação de eventos por docentes, coordenadores e lideranças estudantis (`ORGANIZER`), exigindo aprovação administrativa (`ADMIN`) antes de abrir inscrições | Alta | `auth_service` (RBAC) + `events_service` (`ReviewEvent`) | ✅ Atendido (v1.0) |
| **RF-02** | Exibir em destaque **local, data e horário** dos eventos para orientar estudantes que dependem de transporte escolar intermunicipal | Alta | `events_service` + `frontend` (`components.py`) | ✅ Atendido (refinar UI) |
| **RF-03** | Suportar categoria de **Eventos Esportivos (`SPORTS`)** para Jogos Interclasses e JIFENMG (inscrição individual ou por equipe) | Alta | `events_service` + `registrations_service` | 🔄 Evolução v1.1 |
| **RF-04** | Permitir estrutura hierárquica de **megaeventos** (evento geral + subatividades como minicursos e oficinas) | Média | `events_service` (`parent_event_id`) | 🔄 Evolução v2.0 |
| **RF-05** | Impedir **choque de horários** na inscrição apenas quando ambas as atividades forem **minicursos com vagas limitadas** | Alta | `orchestrator` (`POST /registrations`) | 🔄 Evolução v1.1 |
| **RF-06** | Permitir **inscrição em grupo** realizada pelo professor/responsável de escolas visitantes e associações rurais | Alta | `registrations_service` + `orchestrator` | 🔄 Evolução v2.0 |
| **RF-07** | Permitir configurar por evento se o cancelamento **reabre a vaga automaticamente** ou mantém bloqueada para **remanejamento manual** da coordenação | Média | `events_service` (`auto_reopen_seat`) + `orchestrator` | 🔄 Evolução v1.1 |
| **RF-08** | Disponibilizar registro de presença ágil via **dispositivo móvel (celular)** para os organizadores | Alta | `frontend` (`organizer_view.py`) + `registrations_service` | ✅ Atendido (otimizar mobile) |
| **RF-09** | Configurar por evento se **gera certificado**, **carga horária** e **presença mínima**, exibindo a carga horária no documento emitido | Alta | `events_service` + `registrations_service` (`IssueCertificate`) | 🔄 Evolução v1.1 |
| **RF-10** | Gerar relatório consolidado com **número de eventos, número de participantes e população atendida** (público interno vs. comunidade externa) | Alta | `orchestrator` (`/reports/summary`) + `registrations_service` | 🔄 Evolução v1.1 |

---

### 3.2 Requisitos Não Funcionais (RNF)

| ID | Categoria | Requisito Não Funcional | Justificativa / Métrica | Status |
| :--- | :--- | :--- | :--- | :--- |
| **RNF-01** | **Privacidade (LGPD)** | Listas de inscritos e divulgações de eventos envolvendo menores e visitantes devem exibir **apenas o nome**, ocultando e-mail e dados de contato | Conformidade com LGPD e diretriz explícita da Direção (P17) | 🔄 Ajuste imediato (v1.1) |
| **RNF-02** | **Desempenho e Concorrência** | Suportar picos de **50 a 200 requisições simultâneas** na abertura de inscrições sem duplicidade nem *overbooking* | `FastAPI` assíncrono + `gRPC` HTTP/2 + `UPDATE` atômico em `ReserveSeat` | ✅ Atendido (v1.0) |
| **RNF-03** | **Portabilidade (Mobile-First)** | Interface responsiva e operável confortavelmente em **smartphones** (alunos e organizadores em campo) | `Streamlit` com cards responsivos, `@st.fragment` e botões *full-width* | ✅ Atendido (refinar UX) |
| **RNF-04** | **Confiabilidade em Rede Moderada** | Manter baixo tráfego de rede interno e payloads enxutos para operar em conectividade **nível 3/5** (ginásio, pátio, zona rural) | Serialização binária Protobuf no backend e JSON compacto na borda | ✅ Atendido (v1.0) |
| **RNF-05** | **Interoperabilidade (SOA)** | Permitir integração futura com o **login institucional (SUAP/OAuth2)** e plugar novos canais de notificação (WhatsApp/Push) sem refatorar o núcleo de domínio | Contratos formais OpenAPI e gRPC isolados em `auth_service` e `notification_service` | ✅ Atendido por design (v1.0) |
| **RNF-06** | **Auditabilidade** | Certificados emitidos devem conter código identificador único para verificação pública de autenticidade | Código `SGEA-XXXXXXXX` gerado no `registrations_service` + endpoint público `/certificates/verify/{code}` | 🔄 Complementar rota pública (v1.1) |

---

## 4. Plano de Adaptação e Evolução Arquitetural

A separação do SGEA em **Serviços Corporativos SOA**, **Microsserviços de Domínio** e **Frontend MVVM** permite absorver as demandas levantadas no IFNMG Campus Janaúba de forma incremental, sem quebrar os contratos existentes:

```mermaid
flowchart TB
    subgraph v1["Base Atual (SGEA v1.0)"]
        A1["RBAC 3 perfis + JWT"]
        A2["Reserva atômica de vagas + Saga"]
        A3["SOA Auth + Notification isolados"]
        A4["Frontend MVVM + Motion Design"]
    end

    subgraph v11["Adaptação Imediata (SGEA v1.1 — IFNMG)"]
        B1["LGPD: ocultar e-mail em listagens (apenas nome)"]
        B2["Categoria SPORTS + carga horária + flag gera certificado"]
        B3["Bloqueio de choque de horário para MINICOURSE"]
        B4["Remanejamento manual (auto_reopen_seat) + verificação pública de certificado"]
    end

    subgraph v20["Evolução Futura (SGEA v2.0 — Institucional)"]
        C1["Integração SUAP / OAuth2 no auth_service (SOA)"]
        C2["Inscrição em grupo escolar + Megaeventos (parent_event_id)"]
        C3["Adaptadores WhatsApp/Push no notification_service (SOA)"]
    end

    v1 --> v11 --> v20
```

### Detalhamento por Camada

1. **`auth_service` (SOA):** Mantém os 3 papéis RBAC (`ADMIN`, `ORGANIZER`, `PARTICIPANT`) e o contrato gRPC `ValidateToken`. Na v2.0, recebe um conector OAuth2/OIDC para autenticação unificada com o **SUAP** sem impactar os demais microsserviços.
2. **`events_service` (Domínio):** Incorpora `SPORTS` no `EventType`, campos `workload_hours`, `issues_certificate` e `auto_reopen_seat` (na v1.1), e `parent_event_id` para hierarquia de megaeventos (na v2.0).
3. **`registrations_service` (Domínio):** Aplica minimização de dados (LGPD) omitindo `user_email` nas listagens de presença/inscritos, passa a validar `issues_certificate` e retornar `workload_hours` na emissão do certificado, e prepara suporte a `participant_count` / `is_external` para contabilizar **população atendida** e grupos escolares.
4. **`notification_service` (SOA):** Mantém o contrato `SendNotification` agnóstico ao meio de entrega; novos canais (WhatsApp, Push mobile) serão adicionados via padrão *Adapter/Strategy* assim que o setor discente definir o canal preferencial dos estudantes de ônibus escolar.
5. **`orchestrator` (Gateway):** Assume a validação condicional de **choque de horário entre minicursos** no fluxo de inscrição, respeita `auto_reopen_seat` no cancelamento, expõe o endpoint público de verificação de certificado (`GET /api/v1/certificates/verify/{code}`) e agrega `população atendida` no relatório do Admin.
6. **`frontend` (Streamlit MVVM):** Atualiza `organizer_view.py` para cumprir **RNF-01 (exibir apenas o nome na lista de inscritos)**, reforça destaque visual de local/horário nos cards e adiciona os novos campos de carga horária, categoria esportiva e verificação pública de certificado.
