import os
import sys

import httpx

AUTH_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001").rstrip("/")
ORCH_URL = os.getenv("ORCHESTRATOR_URL", "http://localhost:8000").rstrip("/")


def login(client: httpx.Client, email: str, password: str) -> str:
    resp = client.post(
        f"{AUTH_URL}/auth/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def ensure_user(
    client: httpx.Client,
    admin_headers: dict[str, str],
    name: str,
    email: str,
    password: str,
    role: str,
) -> None:
    resp = client.post(
        f"{AUTH_URL}/users",
        headers=admin_headers,
        json={"name": name, "email": email, "password": password, "role": role},
    )
    if resp.status_code == 201:
        print(f"  [+] Usuário criado: {name} ({email}) [{role}]")
    elif resp.status_code == 409:
        print(f"  [=] Usuário já existe: {email}")
    else:
        resp.raise_for_status()


def ensure_event(
    client: httpx.Client,
    org_headers: dict[str, str],
    admin_headers: dict[str, str],
    existing_by_title: dict[str, dict],
    payload: dict,
    *,
    approve: bool = True,
) -> dict:
    title = payload["title"]
    if title in existing_by_title:
        print(f"  [=] Evento já existe: {title}")
        return existing_by_title[title]

    created = client.post(
        f"{ORCH_URL}/api/v1/events",
        headers=org_headers,
        json=payload,
    )
    created.raise_for_status()
    ev = created.json()

    if approve:
        rev = client.patch(
            f"{ORCH_URL}/api/v1/events/{ev['event_id']}/review",
            headers=admin_headers,
            json={"approve": True},
        )
        rev.raise_for_status()
        ev = rev.json()
        status_label = "APPROVED"
    else:
        status_label = "PENDING"

    print(f"  [+] Evento criado ({status_label}): {title}")
    return ev


def ensure_registration(
    client: httpx.Client,
    user_headers: dict[str, str],
    event_id: str,
    *,
    is_external: bool = False,
) -> str | None:
    resp = client.post(
        f"{ORCH_URL}/api/v1/registrations",
        headers=user_headers,
        json={"event_id": event_id, "is_external": is_external},
    )
    if resp.status_code == 201:
        return resp.json()["registration"]["registration_id"]
    if resp.status_code == 409:
        my_regs = client.get(
            f"{ORCH_URL}/api/v1/registrations/me", headers=user_headers
        )
        my_regs.raise_for_status()
        for r in my_regs.json():
            if r["event_id"] == event_id:
                return r["registration_id"]
        return None
    resp.raise_for_status()
    return None


def main() -> None:
    print("=== Populando SGEA: IV Semana Integrada do Conhecimento (IFNMG Janaúba) ===")

    try:
        with httpx.Client(timeout=10.0) as client:
            # 1. Autentica Admin padrão
            admin_token = login(client, "admin@sgea.edu.br", "admin123")
            admin_h = {"Authorization": f"Bearer {admin_token}"}

            # 2. Cria usuários da comunidade do Campus Janaúba
            print("\n1) Criando usuários de demonstração...")
            ensure_user(
                client, admin_h,
                "Prof. Coord. Informática", "coord.info@ifnmg.edu.br", "ifnmg123", "ORGANIZER"
            )
            ensure_user(
                client, admin_h,
                "Grêmio Estudantil IFNMG", "gremio@ifnmg.edu.br", "ifnmg123", "ORGANIZER"
            )
            ensure_user(
                client, admin_h,
                "Ana Clara (Agropecuária)", "ana.agro@ifnmg.edu.br", "ifnmg123", "PARTICIPANT"
            )
            ensure_user(
                client, admin_h,
                "Lucas Silva (Informática)", "lucas.info@ifnmg.edu.br", "ifnmg123", "PARTICIPANT"
            )
            ensure_user(
                client, admin_h,
                "Prof. Escola Municipal Visitante", "visitante.escola@janauba.mg.gov.br", "ifnmg123", "PARTICIPANT"
            )

            coord_h = {"Authorization": f"Bearer {login(client, 'coord.info@ifnmg.edu.br', 'ifnmg123')}"}
            gremio_h = {"Authorization": f"Bearer {login(client, 'gremio@ifnmg.edu.br', 'ifnmg123')}"}
            ana_h = {"Authorization": f"Bearer {login(client, 'ana.agro@ifnmg.edu.br', 'ifnmg123')}"}
            lucas_h = {"Authorization": f"Bearer {login(client, 'lucas.info@ifnmg.edu.br', 'ifnmg123')}"}
            vis_h = {"Authorization": f"Bearer {login(client, 'visitante.escola@janauba.mg.gov.br', 'ifnmg123')}"}

            # 3. Cria programação da IV Semana Integrada
            print("\n2) Criando programação da IV Semana Integrada do Conhecimento...")
            existing = client.get(f"{ORCH_URL}/api/v1/events", headers=admin_h)
            existing.raise_for_status()
            existing_by_title = {e["title"]: e for e in existing.json()}

            ev_abertura = ensure_event(
                client, coord_h, admin_h, existing_by_title,
                {
                    "title": "Abertura — IV Semana Integrada do Conhecimento",
                    "description": "Cerimônia oficial e mostra de projetos de ensino, pesquisa e extensão.",
                    "event_type": "ACADEMIC_WEEK",
                    "location": "Auditório Central — IFNMG Campus Janaúba",
                    "start_time": "2026-12-14T08:00:00Z",
                    "end_time": "2026-12-14T12:00:00Z",
                    "capacity": 150,
                    "workload_hours": 4,
                    "issues_certificate": True,
                    "auto_reopen_seat": True,
                },
                approve=True,
            )

            ev_mc_soa = ensure_event(
                client, coord_h, admin_h, existing_by_title,
                {
                    "title": "Minicurso: Arquitetura SOA e gRPC na Prática",
                    "description": "Desenvolvimento de microsserviços distribuídos com Python e FastAPI.",
                    "event_type": "MINICOURSE",
                    "location": "Laboratório de Informática 01",
                    "start_time": "2026-12-15T14:00:00Z",
                    "end_time": "2026-12-15T18:00:00Z",
                    "capacity": 20,
                    "workload_hours": 4,
                    "issues_certificate": True,
                    "auto_reopen_seat": False,
                },
                approve=True,
            )

            ensure_event(
                client, coord_h, admin_h, existing_by_title,
                {
                    "title": "Minicurso: Agricultura de Precisão no Semiárido",
                    "description": "Sensores, drones e manejo sustentável no Norte de Minas.",
                    "event_type": "MINICOURSE",
                    "location": "Sala de Agropecuária 02",
                    "start_time": "2026-12-15T14:00:00Z",
                    "end_time": "2026-12-15T18:00:00Z",
                    "capacity": 15,
                    "workload_hours": 4,
                    "issues_certificate": True,
                    "auto_reopen_seat": False,
                },
                approve=True,
            )

            ev_palestra = ensure_event(
                client, coord_h, admin_h, existing_by_title,
                {
                    "title": "Palestra: Pesquisa e Extensão no Semiárido",
                    "description": "Ação aberta à comunidade e produtores rurais da região.",
                    "event_type": "LECTURE",
                    "location": "Sindicato Rural de Janaúba",
                    "start_time": "2026-12-16T19:00:00Z",
                    "end_time": "2026-12-16T21:00:00Z",
                    "capacity": 100,
                    "workload_hours": 2,
                    "issues_certificate": True,
                    "auto_reopen_seat": True,
                },
                approve=True,
            )

            ensure_event(
                client, gremio_h, admin_h, existing_by_title,
                {
                    "title": "Jogos Interclasses — Futsal (IV Semana Integrada)",
                    "description": "Competição esportiva de integração entre as turmas.",
                    "event_type": "SPORTS",
                    "location": "Ginásio Poliesportivo do Campus",
                    "start_time": "2026-12-17T15:00:00Z",
                    "end_time": "2026-12-17T18:00:00Z",
                    "capacity": 30,
                    "workload_hours": 0,
                    "issues_certificate": False,
                    "auto_reopen_seat": True,
                },
                approve=True,
            )

            ensure_event(
                client, coord_h, admin_h, existing_by_title,
                {
                    "title": "Oficina: Robótica Educacional com Escolas da Cidade",
                    "description": "Atividade de extensão aberta para alunos da rede municipal.",
                    "event_type": "WORKSHOP",
                    "location": "Biblioteca Municipal de Janaúba",
                    "start_time": "2026-12-18T09:00:00Z",
                    "end_time": "2026-12-18T12:00:00Z",
                    "capacity": 25,
                    "workload_hours": 3,
                    "issues_certificate": True,
                    "auto_reopen_seat": True,
                },
                approve=False,  # Deixado PENDING para aprovação ao vivo pelo Admin!
            )

            # 4. Inscrições, presença e certificado de exemplo
            print("\n3) Registrando inscrições e certificado de demonstração...")
            reg_ana_id = ensure_registration(
                client, ana_h, ev_abertura["event_id"], is_external=False
            )
            ensure_registration(
                client, ana_h, ev_palestra["event_id"], is_external=False
            )
            ensure_registration(
                client, lucas_h, ev_mc_soa["event_id"], is_external=False
            )
            ensure_registration(
                client, vis_h, ev_abertura["event_id"], is_external=True
            )

            cert_code = ""
            if reg_ana_id:
                client.patch(
                    f"{ORCH_URL}/api/v1/registrations/{reg_ana_id}/attendance",
                    headers=coord_h,
                    json={"attended": True},
                ).raise_for_status()
                cert_resp = client.get(
                    f"{ORCH_URL}/api/v1/registrations/{reg_ana_id}/certificate",
                    headers=ana_h,
                )
                cert_resp.raise_for_status()
                cert_code = cert_resp.json()["certificate_code"]

            print("\n✅ Ambiente populado com sucesso!")
            print("---------------------------------------------------------------")
            print("Contas para demonstração no Streamlit (http://localhost:8501):")
            print("  • Admin:        admin@sgea.edu.br        / admin123")
            print("  • Organizador:  coord.info@ifnmg.edu.br  / ifnmg123")
            print("  • Grêmio (Org): gremio@ifnmg.edu.br      / ifnmg123")
            print("  • Participante: ana.agro@ifnmg.edu.br    / ifnmg123")
            print("  • Participante: lucas.info@ifnmg.edu.br  / ifnmg123")
            if cert_code:
                print(f"\n🎓 Código de Certificado pronto para validar na aba pública: {cert_code}")
            print("---------------------------------------------------------------")

    except httpx.HTTPError as exc:
        print(f"\n❌ Erro ao comunicar com o SGEA ({exc}).")
        print("Certifique-se de que os containers estão rodando: docker compose up -d")
        sys.exit(1)


if __name__ == "__main__":
    main()
