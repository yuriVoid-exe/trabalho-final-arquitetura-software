import grpc
import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from sgea.src.auth_service import (
    database as auth_db,
    grpc_server as auth_grpc,
    main as auth_main,
)
from sgea.src.events_service import database as events_db, grpc_server as events_grpc
from sgea.src.notification_service import (
    database as notif_db,
    grpc_server as notif_grpc,
)
from sgea.src.orchestrator import config as orch_config, main as orch_main
from sgea.src.protos import (
    auth_pb2_grpc,
    events_pb2_grpc,
    notifications_pb2_grpc,
    registrations_pb2_grpc,
)
from sgea.src.registrations_service import (
    database as reg_db,
    grpc_server as reg_grpc,
)


@pytest.fixture
async def ifnmg_mesh(tmp_path, monkeypatch):
    auth_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'auth.db'}")
    events_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'events.db'}")
    reg_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'regs.db'}")
    notif_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'notifs.db'}")

    auth_sm = async_sessionmaker(auth_engine, class_=AsyncSession, expire_on_commit=False)
    events_sm = async_sessionmaker(events_engine, class_=AsyncSession, expire_on_commit=False)
    reg_sm = async_sessionmaker(reg_engine, class_=AsyncSession, expire_on_commit=False)
    notif_sm = async_sessionmaker(notif_engine, class_=AsyncSession, expire_on_commit=False)

    monkeypatch.setattr(auth_db, "async_session_maker", auth_sm)
    monkeypatch.setattr(auth_main, "async_session_maker", auth_sm)
    monkeypatch.setattr(auth_grpc, "async_session_maker", auth_sm)
    monkeypatch.setattr(events_db, "async_session_maker", events_sm)
    monkeypatch.setattr(events_grpc, "async_session_maker", events_sm)
    monkeypatch.setattr(reg_db, "async_session_maker", reg_sm)
    monkeypatch.setattr(reg_grpc, "async_session_maker", reg_sm)
    monkeypatch.setattr(notif_db, "async_session_maker", notif_sm)
    monkeypatch.setattr(notif_grpc, "async_session_maker", notif_sm)

    for engine, base in (
        (auth_engine, auth_db.Base),
        (events_engine, events_db.Base),
        (reg_engine, reg_db.Base),
        (notif_engine, notif_db.Base),
    ):
        async with engine.begin() as conn:
            await conn.run_sync(base.metadata.create_all)

    await auth_main.seed_default_admin()

    auth_srv = grpc.aio.server()
    auth_pb2_grpc.add_AuthServiceServicer_to_server(auth_grpc.AuthGrpcServicer(), auth_srv)
    auth_port = auth_srv.add_insecure_port("127.0.0.1:0")

    events_srv = grpc.aio.server()
    events_pb2_grpc.add_EventsServiceServicer_to_server(events_grpc.EventsGrpcServicer(), events_srv)
    events_port = events_srv.add_insecure_port("127.0.0.1:0")

    reg_srv = grpc.aio.server()
    registrations_pb2_grpc.add_RegistrationsServiceServicer_to_server(
        reg_grpc.RegistrationsGrpcServicer(), reg_srv
    )
    reg_port = reg_srv.add_insecure_port("127.0.0.1:0")

    notif_srv = grpc.aio.server()
    notifications_pb2_grpc.add_NotificationServiceServicer_to_server(
        notif_grpc.NotificationGrpcServicer(), notif_srv
    )
    notif_port = notif_srv.add_insecure_port("127.0.0.1:0")

    await auth_srv.start()
    await events_srv.start()
    await reg_srv.start()
    await notif_srv.start()

    monkeypatch.setattr(orch_config.settings, "auth_grpc_target", f"127.0.0.1:{auth_port}")
    monkeypatch.setattr(orch_config.settings, "events_grpc_target", f"127.0.0.1:{events_port}")
    monkeypatch.setattr(orch_config.settings, "registrations_grpc_target", f"127.0.0.1:{reg_port}")
    monkeypatch.setattr(orch_config.settings, "notification_grpc_target", f"127.0.0.1:{notif_port}")

    async with (
        httpx.AsyncClient(transport=httpx.ASGITransport(app=auth_main.app), base_url="http://auth") as ac,
        httpx.AsyncClient(transport=httpx.ASGITransport(app=orch_main.app), base_url="http://orch") as oc,
    ):
        yield ac, oc

    await auth_srv.stop(grace=0)
    await events_srv.stop(grace=0)
    await reg_srv.stop(grace=0)
    await notif_srv.stop(grace=0)
    await auth_engine.dispose()
    await events_engine.dispose()
    await reg_engine.dispose()
    await notif_engine.dispose()


async def _login(ac: httpx.AsyncClient, email: str, password: str) -> str:
    r = await ac.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return r.json()["access_token"]


async def _setup_users(ac: httpx.AsyncClient):
    admin_tok = await _login(ac, "admin@sgea.edu.br", "admin123")
    admin_h = {"Authorization": f"Bearer {admin_tok}"}

    await ac.post(
        "/users",
        headers=admin_h,
        json={
            "name": "Prof. IFNMG",
            "email": "prof@ifnmg.edu.br",
            "password": "senha123",
            "role": "ORGANIZER",
        },
    )
    org_h = {"Authorization": f"Bearer {await _login(ac, 'prof@ifnmg.edu.br', 'senha123')}"}

    await ac.post(
        "/auth/register",
        json={
            "name": "Visitante Externo",
            "email": "visitante@escola.gov.br",
            "password": "senha123",
        },
    )
    part_h = {
        "Authorization": f"Bearer {await _login(ac, 'visitante@escola.gov.br', 'senha123')}"
    }
    return admin_h, org_h, part_h


async def test_v11_sports_no_certificate_and_manual_reallocation(ifnmg_mesh):
    ac, oc = ifnmg_mesh
    admin_h, org_h, part_h = await _setup_users(ac)

    ev = (
        await oc.post(
            "/api/v1/events",
            headers=org_h,
            json={
                "title": "Jogos Interclasses - Futsal",
                "description": "Competição esportiva da IV Semana Integrada",
                "event_type": "SPORTS",
                "location": "Ginásio Poliesportivo",
                "start_time": "2026-12-16T16:00:00Z",
                "end_time": "2026-12-16T18:00:00Z",
                "capacity": 2,
                "workload_hours": 0,
                "issues_certificate": False,
                "auto_reopen_seat": False,
            },
        )
    ).json()
    ev_id = ev["event_id"]

    await oc.patch(
        f"/api/v1/events/{ev_id}/review", headers=admin_h, json={"approve": True}
    )

    reg = (
        await oc.post(
            "/api/v1/registrations", headers=part_h, json={"event_id": ev_id}
        )
    ).json()["registration"]
    reg_id = reg["registration_id"]

    # Presença registrada, mas evento SPORTS configurado sem certificado -> 409
    att = await oc.patch(
        f"/api/v1/registrations/{reg_id}/attendance",
        headers=org_h,
        json={"attended": True},
    )
    assert att.status_code == 200
    assert "user_email" not in att.json()

    cert = await oc.get(
        f"/api/v1/registrations/{reg_id}/certificate", headers=part_h
    )
    assert cert.status_code == 409

    # Cancelamento com auto_reopen_seat=False mantém vaga retida para remanejamento manual
    await oc.delete(f"/api/v1/registrations/{reg_id}", headers=part_h)
    ev_after = (await oc.get(f"/api/v1/events/{ev_id}", headers=part_h)).json()
    assert ev_after["occupied_seats"] == 1
    assert ev_after["available_seats"] == 1


async def test_v11_minicourse_schedule_conflict_and_lecture_allowed(ifnmg_mesh):
    ac, oc = ifnmg_mesh
    admin_h, org_h, part_h = await _setup_users(ac)

    async def _create_approved(title: str, ev_type: str, start: str, end: str) -> str:
        res = await oc.post(
            "/api/v1/events",
            headers=org_h,
            json={
                "title": title,
                "event_type": ev_type,
                "location": "Lab. Informática",
                "start_time": start,
                "end_time": end,
                "capacity": 10,
            },
        )
        eid = res.json()["event_id"]
        await oc.patch(
            f"/api/v1/events/{eid}/review", headers=admin_h, json={"approve": True}
        )
        return eid

    mc1 = await _create_approved(
        "Minicurso Microsserviços", "MINICOURSE", "2026-12-17T14:00:00Z", "2026-12-17T18:00:00Z"
    )
    mc2 = await _create_approved(
        "Minicurso Agropecuária", "MINICOURSE", "2026-12-17T15:00:00Z", "2026-12-17T17:00:00Z"
    )
    lec = await _create_approved(
        "Palestra Extensão", "LECTURE", "2026-12-17T15:00:00Z", "2026-12-17T17:00:00Z"
    )

    assert (
        await oc.post("/api/v1/registrations", headers=part_h, json={"event_id": mc1})
    ).status_code == 201

    # Choque entre dois MINICOURSE -> 409 Conflict (sem consumir vaga do mc2)
    conflict = await oc.post(
        "/api/v1/registrations", headers=part_h, json={"event_id": mc2}
    )
    assert conflict.status_code == 409
    mc2_state = (await oc.get(f"/api/v1/events/{mc2}", headers=part_h)).json()
    assert mc2_state["occupied_seats"] == 0

    # Palestra no mesmo horário NÃO é bloqueada
    assert (
        await oc.post("/api/v1/registrations", headers=part_h, json={"event_id": lec})
    ).status_code == 201


async def test_v11_lgpd_name_only_public_certificate_and_external_report(ifnmg_mesh):
    ac, oc = ifnmg_mesh
    admin_h, org_h, part_h = await _setup_users(ac)

    ev = (
        await oc.post(
            "/api/v1/events",
            headers=org_h,
            json={
                "title": "Oficina IoT IFNMG",
                "event_type": "WORKSHOP",
                "location": "Biblioteca Municipal",
                "start_time": "2026-12-18T14:00:00Z",
                "end_time": "2026-12-18T20:00:00Z",
                "capacity": 15,
                "workload_hours": 6,
                "issues_certificate": True,
            },
        )
    ).json()
    ev_id = ev["event_id"]
    await oc.patch(
        f"/api/v1/events/{ev_id}/review", headers=admin_h, json={"approve": True}
    )

    reg = (
        await oc.post(
            "/api/v1/registrations",
            headers=part_h,
            json={"event_id": ev_id, "is_external": True},
        )
    ).json()["registration"]
    reg_id = reg["registration_id"]

    # RNF-01 (LGPD): Lista de inscritos não contém user_email
    registrants = (
        await oc.get(f"/api/v1/events/{ev_id}/registrations", headers=org_h)
    ).json()
    assert len(registrants) == 1
    assert registrants[0]["user_name"] == "Visitante Externo"
    assert "user_email" not in registrants[0]

    await oc.patch(
        f"/api/v1/registrations/{reg_id}/attendance",
        headers=org_h,
        json={"attended": True},
    )
    cert = (
        await oc.get(f"/api/v1/registrations/{reg_id}/certificate", headers=part_h)
    ).json()
    assert cert["workload_hours"] == 6
    code = cert["certificate_code"]

    # RNF-06: Verificação pública SEM token JWT
    public_verify = await oc.get(f"/api/v1/certificates/verify/{code}")
    assert public_verify.status_code == 200
    assert public_verify.json()["user_name"] == "Visitante Externo"
    assert public_verify.json()["workload_hours"] == 6

    assert (await oc.get("/api/v1/certificates/verify/SGEA-INVALIDO")).status_code == 404

    # RF-10: Relatório contabiliza população externa atendida
    summary = (await oc.get("/api/v1/reports/summary", headers=admin_h)).json()
    assert summary["external_participants"] == 1
