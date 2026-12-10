# 🎓 SGEA — Sistema de Gerenciamento de Eventos Acadêmicos

> Projeto Final da disciplina de **Arquitetura de Software** (**IFNMG**), unindo **SOA Corporativo**, **Microsserviços de Domínio**, **gRPC/Protobuf**, **Padrão Saga** e **Frontend Reativo MVVM**, validado com levantamento de requisitos reais junto ao **IFNMG — Campus Janaúba**.

* **Autores:** Gabriela Vitória Aquino Pereira · Yuri Matheus Sousa dos Santos
* **Professor:** Felipe Augusto Oliveira Mota
* **Ano:** 2026

---

## 📌 1. Contexto do Problema

Instituições acadêmicas como o **IFNMG Campus Janaúba** organizam anualmente eventos científicos, culturais, esportivos e de extensão (com destaque para a **IV Semana Integrada do Conhecimento**, mostras técnicas, JIFENMG e ações em espaços da cidade como Sindicato Rural e Biblioteca Municipal).

O **SGEA** centraliza todo o ciclo de vida desses eventos, resolvendo problemas críticos levantados em campo:
* Prevenção de *overbooking* em picos de abertura de inscrições (50–200 acessos simultâneos);
* Bloqueio automático de choque de horários apenas entre minicursos de vagas limitadas;
* Privacidade **LGPD** para menores e visitantes (exibição restrita ao nome nas listas de presença);
* Emissão e validação pública de certificados com carga horária e código verificável (`SGEA-XXXXXXXX`);
* Reaproveitamento institucional de **Autenticação** e **Notificações** por outros sistemas do campus.

---

## 🏗️ 2. Arquitetura do Sistema (SOA + Microsserviços + gRPC + MVVM)

```mermaid
flowchart TB
    User["📱 Alunos / Organizadores / Admin\n(Celular 4G via Cloudflare Tunnel / Desktop)"] -->|HTTP/WSS :8501| UI["🖥️ sgea-frontend\n(Streamlit MVVM :8501)"]
    Ext["🏛️ Sistemas Externos IFNMG (SUAP)"] -.->|REST/OpenAPI| Auth["🔐 sgea-auth-service (SOA)\nREST :8001 | gRPC :50051"]
    Ext -.->|REST/OpenAPI| Notif["📬 sgea-notification-service (SOA)\nREST :8004 | gRPC :50054"]

    UI -->|REST/JSON + JWT| Orch["⚡ sgea-orchestrator\n(API Gateway + Saga :8000)"]
    UI -.->|Login / Cadastro| Auth

    Orch ==>|gRPC HTTP/2| Auth
    Orch ==>|gRPC HTTP/2| Events["📅 sgea-events-service (Domínio)\ngRPC :50052 | Health :8002"]
    Orch ==>|gRPC HTTP/2| Regs["🎟️ sgea-registrations-service (Domínio)\ngRPC :50053 | Health :8003"]
    Orch ==>|gRPC HTTP/2| Notif
    Notif -.->|gRPC ValidateToken| Auth

    Auth --- DB1[("auth.db")]
    Notif --- DB2[("notifications.db")]
    Events --- DB3[("events.db")]
    Regs --- DB4[("registrations.db")]
```

### Topologia dos 6 Serviços (Docker Compose)

| Container | Papel Arquitetural | Portas | Persistência Isolada |
| :--- | :--- | :---: | :--- |
| **`sgea-auth-service`** | Serviço Corporativo **SOA** (JWT, RBAC e Usuários) | REST `:8001` / gRPC `:50051` | `auth.db` (`auth_data`) |
| **`sgea-notification-service`** | Serviço Corporativo **SOA** (Notificações e Logs) | REST `:8004` / gRPC `:50054` | `notifications.db` (`notifications_data`) |
| **`sgea-events-service`** | Microsserviço de **Domínio** (Eventos, aprovação e vagas) | gRPC `:50052` / Health `:8002` | `events.db` (`events_data`) |
| **`sgea-registrations-service`** | Microsserviço de **Domínio** (Inscrições, presença, certificados) | gRPC `:50053` / Health `:8003` | `registrations.db` (`registrations_data`) |
| **`sgea-orchestrator`** | **API Gateway & Orquestrador Saga** | REST `:8000` | *Stateless* |
| **`sgea-frontend`** | Interface Web Reativa (**Streamlit MVVM**) | HTTP/WSS `:8501` | *Stateless* |

---

## 👥 3. Perfis de Usuário e Controle de Acesso (JWT + RBAC)

| Perfil | Permissões Principais |
| :--- | :--- |
| **Administrador (`ADMIN`)** | Gerencia usuários (cria, altera papel, ativa/desativa e exclui), aprova/rejeita eventos e consulta relatórios gerais (incluindo população externa atendida). |
| **Organizador (`ORGANIZER`)** | Submete e edita seus próprios eventos, define carga horária/certificação/remanejamento, visualiza inscritos (LGPD: apenas nome) e registra presença via celular. |
| **Participante (`PARTICIPANT`)** | Consulta programação aprovada, realiza inscrição orquestrada, cancela vaga, consulta notificações e emite certificados verificáveis publicamente. |

---

## ⚖️ 4. Principais Decisões Arquiteturais (ADRs)

| Aspecto | Enunciado Original | Decisão Implementada no SGEA |
| :--- | :--- | :--- |
| **Framework Web** | Python + Flask | **Python + FastAPI (ASGI)** — suporte nativo `async/await`, Pydantic v2 e OpenAPI automático. |
| **Comunicação** | 100% REST/JSON | **Híbrida:** REST/JSON na borda (Gateway/SOA) + **gRPC/Protobuf (`.proto`)** assíncrono na malha interna. |
| **Consistência** | Fluxo síncrono simples | **Padrão Saga Orquestrado** com reserva atômica (`ReserveSeat`) e compensação automática (`ReleaseSeat`). |
| **Dados** | Banco próprio por domínio | **Database-per-Service estrito** com volumes Docker isolados e SQLAlchemy assíncrono (`aiosqlite`). |
| **Interface** | Não especificada | **Streamlit no padrão MVVM** com `@st.fragment`, `@st.dialog` e telas personalizadas por perfil RBAC. |

---

## 📚 5. Documentação e Artefatos Acadêmicos

* 📄 **[Documentação Final Completa (Markdown)](docs/DOCUMENTACAO_FINAL_SGEA.md)** · **[PDF](docs/DOCUMENTA%C3%87%C3%83O%20T%C3%89CNICA%20E%20ARQUITETURAL%20DO%20PROJETO%20FINAL_.pdf)** · **[Word (.docx)](docs/SGEA_Documentacao_Final.docx)**
* 🎯 **[Apresentação Final — Slides (PDF)](docs/Sistema%20de%20Gerenciamento%20de%20Eventos%20Acad%C3%AAmicos.pptx%20%283%29.pdf)**
* 📋 **[Levantamento de Requisitos — IFNMG Campus Janaúba](docs/LEVANTAMENTO_REQUISITOS_IFNMG_JANAUBA.md)** (e evidências originais em [`docs/evidencias/`](docs/evidencias/))
* 📐 **[Diagrama de Casos de Uso UML (OOAD) & Fluxo da IV Semana Integrada](docs/CASO_DE_USO_IV_SEMANA_INTEGRADA.md)**

---

## 📂 6. Estrutura do Repositório

```text
.
├── .streamlit/config.toml           # Tema dark + enableStaticServing
├── Dockerfile                       # Build determinístico com uv
├── docker-compose.yml               # Orquestração dos 6 containers na rede sgea-net
├── pyproject.toml & uv.lock         # Dependências gerenciadas pelo uv
├── docs/                            # Documentação final, requisitos IFNMG, UML e evidências
├── scripts/
│   ├── seed_iv_semana_integrada.py  # Popula cenário real da IV Semana Integrada
│   └── build_hero_video.py          # Gerador dos vídeos de fundo (desktop/mobile)
├── tests/                           # 32 testes automatizados (REST, gRPC, E2E Saga e v1.1 IFNMG)
└── sgea/src/
    ├── protos/                      # Contratos .proto e stubs gerados (_pb2 / _pb2_grpc)
    ├── auth_service/                # Serviço SOA de Identidade e RBAC
    ├── notification_service/        # Serviço SOA de Notificações
    ├── events_service/              # Microsserviço de Domínio: Eventos
    ├── registrations_service/       # Microsserviço de Domínio: Inscrições e Certificados
    ├── orchestrator/                # API Gateway REST e Orquestração Saga gRPC
    └── frontend/                    # Interface Streamlit MVVM (models, services, viewmodels, views)
```

---

## 🚀 7. Como Executar, Popular e Testar

### Subir toda a arquitetura (Docker Compose)
```bash
docker compose up --build -d
docker compose ps
```

* **Interface Web (Streamlit MVVM):** `http://localhost:8501`
* **Swagger Orquestrador (Gateway):** `http://localhost:8000/docs`
* **Swagger Auth Service (SOA):** `http://localhost:8001/docs`
* **Swagger Notification Service (SOA):** `http://localhost:8004/docs`

### Popular com o Caso de Uso (IV Semana Integrada do Conhecimento)
```bash
uv run python scripts/seed_iv_semana_integrada.py
```

*Contas de demonstração criadas pelo seed:*
* **Admin:** `admin@sgea.edu.br` / `admin123`
* **Organizador:** `coord.info@ifnmg.edu.br` / `ifnmg123`
* **Participantes:** `ana.agro@ifnmg.edu.br` / `ifnmg123` e `lucas.info@ifnmg.edu.br` / `ifnmg123`

### Executar a Suíte Completa de Testes (32 testes)
```bash
uv run pytest -v
```
