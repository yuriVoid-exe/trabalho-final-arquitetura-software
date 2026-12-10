# 📘 Caso de Uso Prático — IV Semana Integrada do Conhecimento (IFNMG Campus Janaúba)

> Documentação UML no padrão de **Análise e Projeto Orientados a Objetos (OOAD)** aplicando o **SGEA v1.1** ao principal evento anual do IFNMG Campus Janaúba.

---

## 1. Diagrama de Casos de Uso (Padrão UML / OOAD)

Convenções aplicadas conforme a literatura de Análise e Projetos Orientados a Objetos (Bezerra / Larman / Booch):
* **Fronteira do Sistema:** Retângulo delimitando o escopo do SGEA.
* **Atores Primários (à esquerda):** Iniciam interação com o sistema, usando **Generalização (`--|>`)** a partir do ator abstrato `Usuário`.
* **Atores Secundários (à direita):** Serviços corporativos externos (SOA) acionados pelo sistema.
* **Relacionamento `<<include>>`:** Seta tracejada saindo do **caso de uso base → caso de uso incluído** (comportamento obrigatório).
* **Relacionamento `<<extend>>`:** Seta tracejada saindo do **caso de uso extensor → caso de uso base** (comportamento condicional/opcional em pontos de extensão).

### 1.1 Código PlantUML Oficial (Notação UML Estrita — Elipses e Bonecos)

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle
skinparam shadowing false

actor "Usuário" as Usuario
actor "Participante\n(Aluno / Visitante)" as Participante
actor "Organizador\n(Docente / Grêmio)" as Organizador
actor "Administrador\n(Direção / Coordenações)" as Admin
actor "Verificador Externo\n(Escola / Empresa)" as Verificador

Participante --|> Usuario
Organizador --|> Usuario
Admin --|> Usuario

actor "Auth Service\n(SOA)" as AuthSOA <<system>>
actor "Notification Service\n(SOA)" as NotifSOA <<system>>

rectangle "SGEA — IV Semana Integrada do Conhecimento (IFNMG Janaúba)" {
  usecase "UC01: Autenticar Usuário\n(JWT + RBAC)" as UC01
  usecase "UC02: Consultar Programação\ne Locais/Horários" as UC02
  usecase "UC03: Submeter Evento /\nAtividade da Semana" as UC03
  usecase "UC04: Aprovar ou Rejeitar\nAtividade" as UC04
  usecase "UC05: Realizar Inscrição\nem Atividade" as UC05
  usecase "UC06: Reservar Vaga\nAtômica" as UC06
  usecase "UC07: Enviar Notificação\nde Confirmação" as UC07
  usecase "UC08: Bloquear Choque de\nHorário (Minicurso)" as UC08
  usecase "UC09: Cancelar Inscrição" as UC09
  usecase "UC10: Registrar Presença\nvia Celular (LGPD)" as UC10
  usecase "UC11: Emitir Certificado\ncom Carga Horária" as UC11
  usecase "UC12: Validar Autenticidade\nde Certificado" as UC12
  usecase "UC13: Gerar Relatório de\nPopulação Atendida" as UC13
}

Usuario --> UC01
Usuario --> UC02

Participante --> UC05
Participante --> UC09
Participante --> UC11

Organizador --> UC03
Organizador --> UC10

Admin --> UC04
Admin --> UC13

Verificador --> UC12

' Relacionamentos <<include>> (Base ..> Incluído)
UC05 ..> UC01 : <<include>>
UC05 ..> UC06 : <<include>>
UC05 ..> UC07 : <<include>>
UC09 ..> UC07 : <<include>>

' Relacionamentos <<extend>> (Extensor ..> Base)
UC08 ..> UC05 : <<extend>>\n[tipo == MINICOURSE]

' Atores secundários (SOA)
UC01 --> AuthSOA
UC07 --> NotifSOA
@enduml
```

### 1.2 Representação Visual para GitHub (Mermaid)

```mermaid
flowchart LR
    %% Atores Primários
    U(["👤 Usuário"])
    P(["👤 Participante\n(Aluno / Visitante)"])
    O(["👤 Organizador\n(Docente / Grêmio)"])
    A(["👤 Administrador\n(Direção / Coord.)"])
    V(["👤 Verificador Externo\n(Escola / Empresa)"])

    P -. Generalização .-> U
    O -. Generalização .-> U
    A -. Generalização .-> U

    subgraph SGEA["SGEA — IV Semana Integrada do Conhecimento (IFNMG Janaúba)"]
        direction TB
        UC01(["UC01: Autenticar Usuário JWT/RBAC"])
        UC02(["UC02: Consultar Programação"])
        UC03(["UC03: Submeter Atividade"])
        UC04(["UC04: Aprovar/Rejeitar Atividade"])
        UC05(["UC05: Realizar Inscrição"])
        UC06(["UC06: Reservar Vaga Atômica"])
        UC07(["UC07: Enviar Notificação"])
        UC08(["UC08: Bloquear Choque de Horário"])
        UC09(["UC09: Cancelar Inscrição"])
        UC10(["UC10: Registrar Presença LGPD"])
        UC11(["UC11: Emitir Certificado"])
        UC12(["UC12: Validar Certificado Público"])
        UC13(["UC13: Gerar Relatório Geral"])
    end

    %% Atores Secundários SOA
    AuthSOA[["⚙️ Auth Service (SOA)"]]
    NotifSOA[["⚙️ Notification Service (SOA)"]]

    U --- UC01
    U --- UC02
    P --- UC05
    P --- UC09
    P --- UC11
    O --- UC03
    O --- UC10
    A --- UC04
    A --- UC13
    V --- UC12

    UC05 -. "&lt;&lt;include&gt;&gt;" .-> UC01
    UC05 -. "&lt;&lt;include&gt;&gt;" .-> UC06
    UC05 -. "&lt;&lt;include&gt;&gt;" .-> UC07
    UC09 -. "&lt;&lt;include&gt;&gt;" .-> UC07
    UC08 -. "&lt;&lt;extend&gt;&gt; [MINICOURSE]" .-> UC05

    UC01 --- AuthSOA
    UC07 --- NotifSOA
```

---

## 2. Especificação Expandida do Caso de Uso Principal (Padrão Larman)

### **UC05 — Realizar Inscrição em Atividade da IV Semana Integrada**

| Campo | Descrição |
| :--- | :--- |
| **Identificador / Nome** | **UC05** — Realizar Inscrição em Atividade da IV Semana Integrada |
| **Escopo** | SGEA (Sistema de Gerenciamento de Eventos Acadêmicos — v1.1 IFNMG) |
| **Nível** | Objetivo do Usuário |
| **Ator Primário** | Participante (Aluno do Ensino Médio Integrado, Qualificação ou Visitante Externo) |
| **Atores Secundários** | `Auth Service (SOA)`, `Events Service`, `Registrations Service`, `Notification Service (SOA)` |
| **Interessados e Interesses** | • **Participante:** Garantir vaga em minicurso/palestra sem choque de horário e receber local/horário claro (transporte escolar).<br>• **Organizador:** Controlar lotação de laboratórios e lista de presença.<br>• **Direção / Gestão:** Contabilizar público interno e população externa atendida sem *overbooking*. |
| **Pré-condições** | 1. O Participante possui conta cadastrada e token JWT válido (`UC01`).<br>2. A atividade desejada foi previamente submetida (`UC03`) e aprovada pela Direção/Coordenação (`UC04`), estando com status `APPROVED`. |
| **Pós-condições (Sucesso)** | 1. Vaga decrementada atomicamente no `events_service`.<br>2. Inscrição persistida no `registrations_service` com carga horária e flag `is_external`.<br>3. Notificação enviada com local e horário via `notification_service`. |

#### Fluxo Principal (Cenário de Sucesso)
1. O **Participante** acessa o catálogo da **IV Semana Integrada do Conhecimento** via smartphone (`UC02`) e visualiza local, data/horário e vagas disponíveis de cada atividade.
2. O **Participante** seleciona uma atividade aprovada (ex.: *Minicurso: Arquitetura SOA e gRPC na Prática — Lab. Informática 01, 14h–18h*) e aciona **Inscrever-se**.
3. O **Orquestrador** inclui `UC01` validando o token JWT e o papel `PARTICIPANT` via gRPC no `auth_service`.
4. O **Orquestrador** consulta os dados da atividade no `events_service`. *(Ponto de Extensão: `UC08` — se for `MINICOURSE`, verifica conflitos de horário).*
5. O **Orquestrador** inclui `UC06` solicitando reserva atômica de vaga (`ReserveSeat`) no `events_service`.
6. O **Orquestrador** registra a inscrição (`CreateRegistration`) no `registrations_service`, herdando `workload_hours` e `issues_certificate` do evento.
7. O **Orquestrador** inclui `UC07` disparando confirmação via `notification_service` com local e horário explícitos (RF-02).
8. O sistema exibe confirmação visual ao participante (`201 Created` + feedback animado na interface MVVM).

#### Fluxos Alternativos e de Exceção
* **4a. Choque de horário em Minicursos (`<<extend>> UC08`):**
  1. A atividade é do tipo `MINICOURSE` e o participante já está inscrito em outro `MINICOURSE` no mesmo turno (ex.: *Agricultura de Precisão*, 14h–18h).
  2. O Orquestrador interrompe o fluxo antes de reservar vaga e retorna `409 Conflict`, informando o minicurso conflitante.
* **5a. Evento lotado ou não aprovado:**
  1. `events_service` rejeita `ReserveSeat` com `FAILED_PRECONDITION`.
  2. O Orquestrador retorna `409 Conflict` informando indisponibilidade de vagas.
* **6a. Inscrição duplicada (Compensação Saga):**
  1. O participante já possui inscrição `CONFIRMED` naquela atividade.
  2. `registrations_service` aborta com `ALREADY_EXISTS`.
  3. O Orquestrador executa **ação de compensação (`ReleaseSeat`)** no `events_service` para devolver a vaga reservada no passo 5 e retorna `409 Conflict`.
* **7a. Indisponibilidade momentânea do `notification_service`:**
  1. A inscrição permanece confirmada no domínio (`registrations_service`) e o Orquestrador devolve `notification_status = "UNAVAILABLE"` sem perder a vaga do aluno.

#### Requisitos Especiais Relacionados
* **RNF-01 (LGPD):** Na listagem posterior para o organizador (`UC10`), o sistema omite o e-mail pessoal, exibindo apenas o nome do inscrito.
* **RNF-02 (Concorrência):** Reserva de vaga executada por `UPDATE` SQL condicional atômico suportando picos de 50 a 200 acessos simultâneos.
* **RNF-03 / RNF-04 (Mobile & Rede 3/5):** Fluxo enxuto operável via smartphone com serialização binária gRPC interna.

---

## 3. Roteiro Prático de Demonstração (IV Semana Integrada)

Após subir o ambiente e executar `uv run python scripts/seed_iv_semana_integrada.py`, o sistema estará populado com o seguinte cenário real do Campus Janaúba:

| Atividade Criada | Tipo | Local | Regra Demonstrada |
| :--- | :--- | :--- | :--- |
| **Abertura — IV Semana Integrada do Conhecimento** | `ACADEMIC_WEEK` | Auditório Central | Certificado `4h` já emitido para `ana.agro@ifnmg.edu.br` + visitante externo contabilizado |
| **Minicurso: Arquitetura SOA e gRPC na Prática** | `MINICOURSE` | Lab. Informática 01 (14h–18h) | `lucas.info@ifnmg.edu.br` inscrito; `auto_reopen_seat=False` (remanejamento manual) |
| **Minicurso: Agricultura de Precisão no Semiárido** | `MINICOURSE` | Sala Agropecuária 02 (14h–18h) | Mesmo horário do Lab. Informática → demonstra bloqueio `409` para Lucas |
| **Palestra: Pesquisa e Extensão no Semiárido** | `LECTURE` | Sindicato Rural de Janaúba (19h–21h) | Evento externo ao campus com aviso claro de local/horário |
| **Jogos Interclasses — Futsal** | `SPORTS` | Ginásio Poliesportivo | Categoria esportiva configurada **sem certificado** (`issues_certificate=False`) |
| **Oficina: Robótica com Escolas da Cidade** | `WORKSHOP` | Biblioteca Municipal de Janaúba | Deixada propositalmente **`PENDING`** para aprovação ao vivo pelo Admin |
