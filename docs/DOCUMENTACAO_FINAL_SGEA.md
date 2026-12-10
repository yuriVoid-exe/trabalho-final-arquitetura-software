# 🎓 SGEA — Sistema de Gerenciamento de Eventos Acadêmicos

**Documentação Técnica e Arquitetural do Projeto Final**

* **Disciplina:** Arquitetura de Software
* **Instituição / Contexto de Estudo:** IFNMG — Campus Janaúba
* **Autor(es):** `[Preencher com seu(s) nome(s)]`
* **Professor(a):** `[Preencher com o nome do(a) professor(a)]`
* **Data:** Dezembro de 2026
* **Repositório GitHub:** `[Inserir URL do repositório]`

---

## Resumo Executivo

O **SGEA (Sistema de Gerenciamento de Eventos Acadêmicos)** é uma plataforma distribuída projetada para automatizar o ciclo completo de eventos institucionais (semanas acadêmicas, palestras, minicursos, oficinas e competições esportivas) no contexto do **IFNMG — Campus Janaúba**.

Para atender às exigências de reuso corporativo, baixo acoplamento, escalabilidade e tipagem estrita, o sistema adota uma **arquitetura híbrida** que combina **SOA (*Service-Oriented Architecture*)** para serviços corporativos transversais (Autenticação e Notificações) e **Microsserviços orientados a domínio** com isolamento estrito de dados (*Database-per-Service*) para Eventos e Inscrições. A comunicação externa utiliza **REST/JSON documentado via OpenAPI**, enquanto a malha interna opera com **gRPC sobre HTTP/2 e Protocol Buffers (`.proto`)** coordenada por um **Orquestrador com padrão Saga**. A camada de apresentação foi construída em **Streamlit seguindo o padrão MVVM (*Model-View-ViewModel*)**, validada por **32 testes automatizados (`pytest`)** e containerizada em **6 serviços isolados via Docker Compose**.

---

## 1. Contextualização e Definição do Problema

O **IFNMG Campus Janaúba** atende majoritariamente estudantes adolescentes do Ensino Médio Integrado ao Técnico (Agropecuária, Informática e Vigilância em Saúde), alunos de qualificação profissional e comunidade externa, incluindo discentes de cidades vizinhas que utilizam transporte escolar e escolas municipais/rurais convidadas.

O calendário anual reúne eventos científicos, culturais, esportivos e de extensão — com destaque para a **IV Semana Integrada do Conhecimento**, realizada tanto no campus quanto em espaços externos da cidade (como o Sindicato Rural e a Biblioteca Municipal). A gestão manual ou descentralizada por planilhas e formulários isolados gera gargalos críticos:
* Risco de *overbooking* (vagas duplicadas ou acima da lotação de laboratórios) nos picos de abertura de inscrições;
* Ausência de controle automático de choque de horários entre minicursos simultâneos;
* Dificuldade de controle de presença em campo via celular e exposição indevida de dados pessoais de menores de idade (LGPD);
* Falta de rastreabilidade para emissão e validação pública de certificados com carga horária;
* Incapacidade de reaproveitar autenticação e envio de avisos por outros sistemas do campus.

---

## 2. Levantamento de Requisitos (IFNMG Campus Janaúba)

Foi conduzida uma entrevista estruturada (18 questões em 4 blocos) com a **Direção de Administração e Planejamento** do IFNMG Campus Janaúba em 09/12/2026 (evidências originais armazenadas em `docs/evidencias/`).

### 2.1. Requisitos Funcionais (RF)

| ID | Requisito Funcional | Origem | Implementação no SGEA |
| :--- | :--- | :---: | :--- |
| **RF-01** | Cadastro e autenticação com controle de acesso por perfis (`ADMIN`, `ORGANIZER`, `PARTICIPANT`), permitindo gestão completa (criação, alteração de perfil, ativação/desativação e exclusão) pelo Administrador | P3, P4 | `auth_service` (JWT + RBAC) + painel Admin |
| **RF-02** | Submissão de eventos por docentes, coordenadores e grêmio (`ORGANIZER`), com aprovação administrativa obrigatória (`ADMIN`) antes da publicação | P3, P4 | `events_service` (`PENDING → APPROVED/REJECTED`) |
| **RF-03** | Destaque claro de local, data e horário para apoio logístico a estudantes que dependem de ônibus escolar | P2 | Cards e notificações com local/horário explícitos |
| **RF-04** | Suporte à categoria de **Eventos Esportivos (`SPORTS`)** para Jogos Interclasses e seletivas JIFENMG | P7 | `events.proto` (`EventType.SPORTS`) |
| **RF-05** | Bloqueio automático de **choque de horário** exclusivamente entre **minicursos** de vagas limitadas no mesmo turno | P6 | Validação condicional no `orchestrator` (`409 Conflict`) |
| **RF-06** | Configuração por evento de reabertura automática de vaga ou **remanejamento manual** pela coordenação em caso de cancelamento | P8 | Flag `auto_reopen_seat` em `events_service` + `orchestrator` |
| **RF-07** | Registro de presença ágil via **smartphone** pelo organizador responsável pelo evento | P9, P15 | Chamada Mobile e Chamada Rápida no `frontend` |
| **RF-08** | Emissão idempotente de certificados vinculada à presença confirmada, respeitando carga horária (`workload_hours`) e flag `issues_certificate` | P10 | `registrations_service` (`IssueCertificate`) |
| **RF-09** | Relatório consolidado gerencial com total de eventos, inscrições, presenças, certificados e **população externa atendida** | P12 | `GET /api/v1/reports/summary` (chamada paralela gRPC) |
| **RF-10** | Registro de inscrição em grupo para escolas visitantes e hierarquia de megaeventos (`parent_event_id`) | P1, P5 | Mapeado no roadmap **v2.0** (extensível sem quebra) |

### 2.2. Requisitos Não Funcionais (RNF)

| ID | Categoria | Descrição e Critério | Atendimento Arquitetural |
| :--- | :--- | :--- | :--- |
| **RNF-01** | **Privacidade (LGPD)** | Listagens de inscritos para chamadas devem divulgar **apenas o nome** dos participantes (menores e visitantes), omitindo e-mail pessoal | `registrations_service` mascara `user_email` e `orchestrator` projeta `EventRegistrantOut` |
| **RNF-02** | **Desempenho e Concorrência** | Suportar picos de **50 a 200 acessos simultâneos** na abertura de inscrições sem *overbooking* | `FastAPI` assíncrono (ASGI), `gRPC` HTTP/2 e `UPDATE` SQL atômico em `ReserveSeat` |
| **RNF-03** | **Portabilidade (Mobile-First)** | Interface utilizável confortavelmente em **smartphones** por alunos e organizadores | Layout responsivo Streamlit + fragmentos `@st.fragment` + inputs `16px` |
| **RNF-04** | **Eficiência em Rede Moderada** | Operar com baixo consumo de banda em conectividade nível **3/5** (ginásio, pátio, zona rural) | Serialização binária compacta (Protocol Buffers) entre serviços internos |
| **RNF-05** | **Interoperabilidade (SOA)** | Permitir integração futura com login institucional (**SUAP**) e novos canais de aviso (WhatsApp/Push) | Serviços corporativos isolados com contratos OpenAPI e gRPC independentes |
| **RNF-06** | **Auditabilidade** | Disponibilizar código identificador verificável publicamente nos certificados emitidos | Código único `SGEA-XXXXXXXX` + rota pública `GET /api/v1/certificates/verify/{code}` |

---

## 3. Arquitetura do Sistema e Decisões Arquiteturais (ADRs)

### 3.1. Topologia dos 6 Serviços (Docker Compose)

| Serviço | Papel Arquitetural | Portas | Banco Isolado |
| :--- | :--- | :---: | :--- |
| **`auth-service`** | Serviço Corporativo **SOA** (Autenticação JWT, RBAC e Usuários) | REST `:8001` / gRPC `:50051` | `auth.db` (`auth_data`) |
| **`notification-service`** | Serviço Corporativo **SOA** (Disparo e histórico de notificações) | REST `:8004` / gRPC `:50054` | `notifications.db` (`notifications_data`) |
| **`events-service`** | Microsserviço de **Domínio** (Eventos, aprovação e vagas atômicas) | gRPC `:50052` / Health `:8002` | `events.db` (`events_data`) |
| **`registrations-service`** | Microsserviço de **Domínio** (Inscrições, presença e certificados) | gRPC `:50053` / Health `:8003` | `registrations.db` (`registrations_data`) |
| **`orchestrator`** | **API Gateway & Orquestrador** (Borda REST/OpenAPI + Saga gRPC) | REST `:8000` | *Stateless* (sem banco) |
| **`frontend`** | Interface Web Reativa (**Streamlit MVVM** + Vídeo Hero) | HTTP/WSS `:8501` | *Stateless* (sessão UI) |

### 3.2. Registros de Decisões Arquiteturais (ADRs)

* **ADR-001 — FastAPI em substituição ao Flask:** O FastAPI fornece suporte nativo a `async/await` (ASGI), validação estrita via Pydantic v2 e geração automática de contratos OpenAPI/Swagger (`/docs`), eliminando bibliotecas extras (`flasgger`/`flask-smorest`) e evitando bloqueio de threads no Orquestrador.
* **ADR-002 — Comunicação Híbrida (REST/JSON na Borda + gRPC/Protobuf Interno):** Manteve-se REST/JSON na exposição externa (Orquestrador e interfaces SOA) para compatibilidade universal com navegadores e outros sistemas da universidade; internamente adotou-se **gRPC sobre HTTP/2 com arquivos `.proto`** (*Contract-First*), reduzindo latência e garantindo tipagem forte contra quebras silenciosas de payload JSON.
* **ADR-003 — Mapeamento Semântico de Erros (gRPC ↔ HTTP):** O Orquestrador traduz de forma padronizada os códigos `grpc.StatusCode` para os códigos HTTP exigidos:
  * `OK` → `200 OK` / `201 Created`
  * `INVALID_ARGUMENT` → `400 Bad Request`
  * `UNAUTHENTICATED` → `401 Unauthorized`
  * `PERMISSION_DENIED` → `403 Forbidden`
  * `NOT_FOUND` → `404 Not Found`
  * `ALREADY_EXISTS` / `FAILED_PRECONDITION` / `RESOURCE_EXHAUSTED` → `409 Conflict`
  * `UNAVAILABLE` → `503 Service Unavailable`
* **ADR-004 — Isolamento Estrito de Dados (*Database-per-Service*):** Cada microsserviço gerencia exclusivamente o seu próprio banco SQLite assíncrono (`aiosqlite`) em volume Docker dedicado, proibindo junções SQL diretas entre domínios.
* **ADR-005 — Padrão Saga Orquestrado com Compensação:** No fluxo de inscrição (`POST /api/v1/registrations`), o Orquestrador verifica conflito de horário em minicursos, reserva a vaga em `events-service` (`ReserveSeat`) e tenta criar a inscrição em `registrations-service` (`CreateRegistration`). Caso ocorra falha ou duplicidade (`ALREADY_EXISTS`), o Orquestrador executa automaticamente a transação de compensação (`ReleaseSeat`), garantindo consistência sem bloqueio distribuído (*2PC*).

---

## 4. Contratos Formais (*Contract-First*) e Segurança

### 4.1. Contratos Protocol Buffers (`.proto`)
Os contratos internos estão versionados em `sgea/src/protos/` (`auth.proto`, `events.proto`, `registrations.proto`, `notifications.proto`) e compilados deterministicamente via `grpc_tools.protoc` para gerar as classes de serialização (`*_pb2.py`) e os *Stubs/Servicers* (`*_pb2_grpc.py`). Campos evolutivos da v1.1 utilizaram `optional` no proto3 (`HasField`), preservando compatibilidade retroativa com clientes existentes.

### 4.2. Segurança JWT e RBAC
* Senhas armazenadas com hash **Argon2** via `pwdlib` (padrão atual recomendado pelo ecossistema FastAPI).
* Tokens **JWT (HS256)** emitidos pelo `auth-service` carregam `sub`, `email`, `name` e `role` (`ADMIN`, `ORGANIZER`, `PARTICIPANT`).
* Todas as rotas protegidas do Orquestrador e do `notification-service` validam o token e a permissão RBAC em tempo real chamando `AuthService.ValidateToken` via gRPC, garantindo revogação imediata caso uma conta seja desativada ou excluída pelo Administrador.

---

## 5. Camada de Apresentação: Frontend MVVM e Identidade Visual

Para evitar acoplamento entre interface e lógica de chamadas HTTP no Streamlit, aplicou-se o padrão **MVVM (*Model-View-ViewModel*)** em `sgea/src/frontend/`:
* **Model (`models/dtos.py`):** Objetos Pydantic puros (`EventDTO`, `RegistrationDTO`, `EventRegistrantDTO`, `CertificateDTO`, `SummaryReportDTO`), sem importar `streamlit`.
* **Service (`services/api_client.py`):** Cliente HTTP síncrono (`httpx`) encapsulando toda comunicação com `auth-service` (`:8001`) e `orchestrator` (`:8000`) e convertendo respostas de erro em `ApiError`.
* **ViewModel (`viewmodels/`):** `AuthViewModel`, `EventsViewModel` e `DashboardViewModel` gerenciam o estado reativo em `st.session_state` e expõem comandos de negócio (`login()`, `enroll()`, `record_attendance()`, `delete_user()`).
* **View (`views/`):** Interfaces personalizadas por perfil RBAC no estilo **"Vidro sobre Vídeo"**, com vídeo aéreo do IFNMG Campus Janaúba ao fundo (desktop 16:9 e mobile 9:16), cartões *glassmorphism*, `@st.fragment` para atualizações parciais sem recarregamento total, `@st.dialog` para edição, chamada rápida, exclusão segura e exibição do certificado oficial com a marca protegida do IFNMG.

---

## 6. Caso de Uso Prático: IV Semana Integrada do Conhecimento

O arquivo `docs/CASO_DE_USO_IV_SEMANA_INTEGRADA.md` formaliza o Diagrama de Casos de Uso UML (OOAD — Fronteira do Sistema, Atores com Generalização, Atores Secundários SOA, `<<include>>` e `<<extend>>`) e a especificação expandida do fluxo **UC05 — Realizar Inscrição**.

Para demonstração realista, o script idempotente `scripts/seed_iv_semana_integrada.py` popula o ambiente com 5 usuários do campus e 6 atividades reais:
1. **Abertura — IV Semana Integrada do Conhecimento** (`ACADEMIC_WEEK`, Auditório Central, certificado `4h` já emitido para validação pública).
2. **Minicurso: Arquitetura SOA e gRPC na Prática** (`MINICOURSE`, Lab. Informática 01, `14h–18h`, remanejamento manual).
3. **Minicurso: Agricultura de Precisão no Semiárido** (`MINICOURSE`, Sala Agro 02, `14h–18h` — demonstra bloqueio `409 Conflict` por choque de horário).
4. **Palestra: Pesquisa e Extensão no Semiárido** (`LECTURE`, Sindicato Rural de Janaúba, `19h–21h`).
5. **Jogos Interclasses — Futsal** (`SPORTS`, Ginásio Poliesportivo, sem certificado).
6. **Oficina: Robótica Educacional com Escolas da Cidade** (`WORKSHOP`, Biblioteca Municipal, status `PENDING` para aprovação ao vivo pelo Admin).

---

## 7. Garantia de Qualidade, Testes e Implantação

### 7.1. Suíte de Testes Automatizados (`pytest`)
Todos os serviços contam com testes assíncronos (`pytest-asyncio` + `httpx`) utilizando bancos SQLite temporários isolados (`tmp_path`) e servidores gRPC reais em portas efêmeras (`127.0.0.1:0`), totalizando **32 testes automatizados**:
* `tests/test_auth_service.py` (**10 testes**): registro, conflito `409`, validação `400`, login/credenciais `401`, RBAC `403`, ciclo CRUD + exclusão de usuários e chamadas gRPC (`ValidateToken` / `GetUserById`).
* `tests/test_events_service.py` (**6 testes**): criação, validação de datas, controle de posse (`PERMISSION_DENIED`), aprovação, reserva/liberação atômica de vagas e resumo.
* `tests/test_registrations_service.py` (**6 testes**): inscrição, duplicidade (`ALREADY_EXISTS`), cancelamento, listagens, presença e emissão idempotente de certificado.
* `tests/test_notification_service.py` (**5 testes**): contratos REST/RBAC com validação gRPC real contra servidor de autenticação e RPCs de envio/listagem.
* `tests/test_orchestrator_e2e.py` (**2 testes**): malha completa dos 5 serviços backend simultâneos validando o fluxo de ponta a ponta e compensação Saga.
* `tests/test_v11_ifnmg.py` (**3 testes**): validação específica das regras do IFNMG (esportes sem certificado, remanejamento manual, choque de horário em minicursos, privacidade LGPD apenas nome, verificação pública de certificado e população externa).

### 7.2. Execução e Demonstração Pública
* **Ambiente completo (1 comando):** `docker compose up --build -d`
* **Carga da IV Semana Integrada:** `uv run python scripts/seed_iv_semana_integrada.py`
* **Suíte completa de testes:** `uv run pytest -v`
* **Acesso externo via QR Code (Garuda Linux):** Exposição segura da porta `8501` via **Cloudflare Tunnel** (`cloudflared tunnel --url http://localhost:8501`) com geração de QR Code via `qrencode`.

---

## 8. Conclusão e Evoluções Futuras (v2.0)

A solução entregue comprova na prática os benefícios da combinação **SOA + Microsserviços + gRPC + MVVM**. A separação de responsabilidades permitiu absorver requisitos críticos levantados diretamente na entrevista com o IFNMG Campus Janaúba (como privacidade LGPD, bloqueio condicional de minicursos e verificação pública de certificados) sem refatoração estrutural.

Como evoluções naturais (**v2.0**) sustentadas pela mesma base arquitetural, destacam-se:
1. Integração OAuth2/OIDC do `auth_service` com o **SUAP** institucional do IFNMG;
2. Suporte a inscrição em grupo para professores de escolas visitantes e vínculo hierárquico de megaeventos (`parent_event_id`);
3. Novos adaptadores de canal no `notification_service` (WhatsApp / Push) conforme definição do setor discente.
