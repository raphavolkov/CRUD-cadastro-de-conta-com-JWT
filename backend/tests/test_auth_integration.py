from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.main import app
from app.models import AccessLog, User
from app.security import get_current_session


def test_rota_raiz(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Api no ar"}


def test_cadastrar_usuario(client: TestClient) -> None:

    response = client.post(
        "/api/auth/register",
        json={
            "name": "teste",
            "email": "teste@teste.com",
            "password": "senha123456",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "teste"
    assert data["email"] == "teste@teste.com"
    assert "id" in data
    assert "password_hash" not in data


def test_cadastrar_usuario_sem_nome(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"email": "teste@teste.com", "password": "Senha123456"},
    )

    assert response.status_code == 422


def test_cadastrar_usuario_sem_senha(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"name": "teste", "email": "teste@teste.com"},
    )

    assert response.status_code == 422


def test_cadastrar_usuario_email_duplicado(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "teste12345678",
    }

    primeira_resposta = client.post("/api/auth/register", json=payload)
    segunda_resposta = client.post("/api/auth/register", json=payload)

    assert primeira_resposta.status_code == 201
    assert segunda_resposta.status_code == 400


def test_cadastrar_usuario_com_email_invalido(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"name": "teste", "email": "email_invalido", "senha": "Senha123456"},
    )

    assert response.status_code == 422


def test_cadastrar_usuario_com_senha_curta(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "name": "teste",
            "email": "teste@teste.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_cadastrar_usuario_sem_dados(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={},
    )

    assert response.status_code == 422


def test_login_sem_dados(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={},
    )

    assert response.status_code == 422


def test_login_sucesso(client: TestClient) -> None:
    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "teste",
            "email": "teste@teste.com",
            "password": "senha123456",
        },
    )

    assert cadastro.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={"email": "teste@teste.com", "password": "senha123456"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"


def test_login_sem_senha(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={
            "email": "teste@teste.com",
        },
    )

    assert response.status_code == 422


def test_login_senha_invalida(client: TestClient) -> None:
    dados_usuario = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "senha123456",
    }

    cadastro = client.post("/api/auth/register", json=dados_usuario)

    assert cadastro.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": dados_usuario["email"],
            "password": "senha_errada123456",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou senha inválidos"


def test_login_email_invalido(client: TestClient) -> None:
    dados_usuario = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "senha123456",
    }

    cadastro = client.post("/api/auth/register", json=dados_usuario)

    assert cadastro.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": "testeemailerrado@teste.com",
            "password": dados_usuario["password"],
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou senha inválidos."


def test_login_com_sessao_ativa(client: TestClient) -> None:
    dados_usuario = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "senha123456",
    }

    cadastro = client.post("/api/auth/register", json=dados_usuario)

    assert cadastro.status_code == 201

    dados_login = {
        "email": dados_usuario["email"],
        "password": dados_usuario["password"],
    }

    primeiro_login = client.post("/api/auth/login", json=dados_login)

    assert primeiro_login.status_code == 200

    segundo_login = client.post("/api/auth/login", json=dados_login)

    assert segundo_login.status_code == 409
    assert segundo_login.json()["detail"] == ("Essa conta já está conectada")


def test_login_novamente_apos_logout(client: TestClient) -> None:
    payload = {"name": "Teste", "email": "relogin@email.com", "password": "Senha123!"}

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    credenciais = {
        "email": payload["email"],
        "password": payload["password"],
    }

    primeiro_login = client.post("/api/auth/login", json=credenciais)
    assert primeiro_login.status_code == 200

    token = primeiro_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    logout = client.post("/api/auth/logout", headers=headers)
    assert logout.status_code == 200

    segundo_login = client.post("/api/auth/login", json=credenciais)
    assert segundo_login.status_code == 200
    assert "access_token" in segundo_login.json()
    assert segundo_login.json()["token_type"] == "bearer"


def test_login_email_inexistente(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={
            "email": "naoexiste@teste.com",
            "password": "senha123456",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou senha inválidos."


def test_login_sem_email(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"password": "Senha123456"},
    )

    assert response.status_code == 422


def test_login_com_erro_ao_salvar_sessao(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    dados_login = {"email": payload["email"], "password": payload["password"]}

    with patch("app.routers.auth.Session.commit") as mock_commit:
        mock_commit.side_effect = [
            None,
            IntegrityError("INSERT", {}, Exception("Erro Simulado")),
        ]

        response = client.post("/api/auth/login", json=dados_login)

    assert response.status_code == 409
    assert response.json()["detail"] == "Essa conta já está conectada"


def test_logout_sucesso(client: TestClient) -> None:
    payload = {
        "name": "Teste",
        "email": "logout@email.com",
        "password": "Senha123!",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    logout = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert logout.status_code == 200
    assert logout.json()["message"] == "Logout realizado com sucesso"


def test_logout_sem_token(client: TestClient) -> None:
    response = client.post("/api/auth/logout")

    assert response.status_code == 401


def test_logout_com_token_malformado(client: TestClient) -> None:
    response = client.post(
        "/api/auth/logout",
        headers={
            "Authorization": "Bearer token_invalido",
        },
    )

    assert response.status_code == 401


def test_logout_sem_sessao_ativa(client: TestClient) -> None:
    def override_get_current_session():
        return ("usuario-inexistente", "sessao-inexistente")

    app.dependency_overrides[get_current_session] = override_get_current_session

    try:
        response = client.post("/api/auth/logout")
    finally:
        app.dependency_overrides.pop(get_current_session, None)

    assert response.status_code == 404
    assert response.json()["detail"] == "Nenhuma sessão ativa encontrada"


def test_token_invalido_apos_logout(client: TestClient) -> None:
    payload = {
        "name": "Teste",
        "email": "token.logout@email.com",
        "password": "Senha123!",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    dados_login = login.json()
    access_token = dados_login["access_token"]
    refresh_token = dados_login["refresh_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    logout = client.post("/api/auth/logout", headers=headers)
    assert logout.status_code == 200

    resposta = client.post("/api/auth/logout", headers=headers)
    assert resposta.status_code == 401

    resposta_refresh = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert resposta_refresh.status_code == 401


def test_buscar_proprio_usuario(client: TestClient) -> None:
    payload = {"name": "teste", "email": "me@teste.com", "password": "Senha123456"}

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == payload["name"]
    assert data["email"] == payload["email"]
    assert "id" in data
    assert "password_hash" not in data


def test_buscar_proprio_usuario_sem_token(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_buscar_proprio_usuario_com_token_invalido(client: TestClient) -> None:
    response = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer token_invalido"}
    )

    assert response.status_code == 401


def test_buscar_proprio_usuario_com_token_expirado(
    client: TestClient,
) -> None:
    from datetime import timedelta

    from app.security import create_access_token

    payload = {
        "name": "teste",
        "email": "token.expirado@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = create_access_token(
        data={"sub": cadastro.json()["id"], "session_id": "sessao-inexistente"},
        expires_delta=timedelta(seconds=-1),
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_buscar_proprio_usuario_com_sessao_inexistente(
    client: TestClient,
) -> None:
    from app.security import create_access_token

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": "sessao.inexistente@email.com",
            "password": "Senha123456",
        },
    )
    assert cadastro.status_code == 201

    token = create_access_token(
        data={
            "sub": cadastro.json()["id"],
            "session_id": "sessao-inexistente",
        },
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_buscar_proprio_usuario_apos_logout(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    logout = client.post("/api/auth/logout", headers=headers)

    assert logout.status_code == 200

    response = client.get("/api/auth/me", headers=headers)

    assert response.status_code == 401


def test_buscar_proprio_usuario_com_sessao_revogada(
    client: TestClient,
    db: Session,
) -> None:
    from datetime import UTC, datetime

    from app.security import decode_access_token

    payload = {
        "name": "Teste",
        "email": "sessao.revogada@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    user_id, session_id = decode_access_token(token)

    sessao = (
        db.query(AccessLog)
        .filter(
            AccessLog.session_id == session_id,
            AccessLog.user_id == user_id,
        )
        .first()
    )
    assert sessao is not None
    assert sessao.logout_at is None

    sessao.logout_at = datetime.now(UTC)
    db.commit()

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_buscar_proprio_usuario_nao_encontrado(client: TestClient, db: Session) -> None:
    payload = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    dados_login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert dados_login.status_code == 200

    token = dados_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    usuario = db.query(User).filter(User.email == payload["email"]).first()

    assert usuario is not None

    db.delete(usuario)
    db.commit()

    response = client.get("/api/auth/me", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Usuário não encontrado."


def test_buscar_logs_sem_token(client: TestClient) -> None:
    response = client.get("/api/auth/logs")

    assert response.status_code == 401


def test_buscar_logs_com_token_invalido(client: TestClient) -> None:
    response = client.get(
        "/api/auth/logs",
        headers={"Authorization": "Bearer token_invalido"},
    )

    assert response.status_code == 401


def test_buscar_logs_com_token_expirado(client: TestClient) -> None:
    from datetime import timedelta

    from app.security import create_access_token

    payload = {
        "name": "logs.expirado@email.com",
        "email": "logs.expirado@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    token = create_access_token(
        data={
            "sub": cadastro.json()["id"],
            "session_id": "sessao-inexistente",
        },
        expires_delta=timedelta(seconds=-1),
    )

    response = client.get(
        "/api/auth/logs",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_buscar_logs_com_pagina_invalida(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?page=0", headers=headers)

    assert response.status_code == 400
    assert response.json()["detail"] == "A página deve ser maior ou igual a 1."


def test_buscar_logs_com_limite_minimo(client: TestClient) -> None:
    payload = {
        "name": "Teste Limite Minimo",
        "email": "limite.minimo@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.get(
        "/api/auth/logs?limit=1",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["limit"] == 1
    assert len(data["items"]) <= 1
    assert data["total"] >= 1


def test_buscar_logs_com_limite_maximo(client: TestClient) -> None:
    payload = {
        "name": "Teste Limite Maximo",
        "email": "testelimitemaximo@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?limit=100", headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 100
    assert len(data["items"]) <= 100


def test_buscar_logs_com_limite_invalido(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?limit=0", headers=headers)

    assert response.status_code == 400
    assert response.json()["detail"] == ("O limite deve estar entre 1 e 100.")


def test_buscar_logs_com_limite_acima_do_maximo(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?limit=101", headers=headers)

    assert response.status_code == 400
    assert response.json()["detail"] == ("O limite deve estar entre 1 e 100.")


def test_buscar_logs_com_limite_negativo(client: TestClient) -> None:
    payload = {
        "name": "Teste Limite Negativo",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?limit=-1", headers=headers)

    assert response.status_code == 400
    assert response.json()["detail"] == ("O limite deve estar entre 1 e 100.")


def test_buscar_logs_sucesso(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs", headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert data["page"] == 1
    assert data["limit"] == 10
    assert data["total"] >= 1
    assert data["pages"] >= 1

    log = data["items"][0]

    assert log["name"] == payload["name"]
    assert log["email"] == payload["email"]
    assert "login_at" in log
    assert "logout_at" in log


def test_buscar_logs_paginacao(client: TestClient) -> None:
    payload = {
        "name": "Teste Paginacao",
        "email": "paginacao@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    credenciais = {"email": payload["email"], "password": payload["password"]}

    for _ in range(3):
        login = client.post("/api/auth/login", json=credenciais)

        assert login.status_code == 200

        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        logout = client.post("/api/auth/logout", headers=headers)

        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?page=2&limit=2", headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 2
    assert data["limit"] == 2
    assert data["total"] == 4
    assert data["pages"] == 2
    assert len(data["items"]) == 2


def test_buscar_logs_pagina_sem_registro(client: TestClient) -> None:
    payload = {
        "name": "Teste Pagina Vazia",
        "email": "pagina.vazia@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?page=99&limit=10", headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["page"] == 99
    assert data["limit"] == 10
    assert data["total"] >= 1
    assert data["pages"] >= 1


def test_buscar_logs_sem_registro(client: TestClient) -> None:
    payload = {
        "name": "Usuario Sem Logs",
        "email": "sem.logs@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?page=99&limit=10", headers=headers)

    assert response.status_code == 200

    data = response.json()
    assert data["items"] == []
    assert data["page"] == 99
    assert data["limit"] == 10


def test_buscar_logs_ordenados_por_login_mais_recente(client: TestClient) -> None:
    payload = {
        "name": "Teste ordenacao",
        "email": "ordenacao@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)

    assert cadastro.status_code == 201

    credenciais = {"email": payload["email"], "password": payload["password"]}

    for _ in range(2):
        login = client.post("/api/auth/login", json=credenciais)

        assert login.status_code == 200

        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        logout = client.post("/api/auth/logout", headers=headers)

        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?limit=10", headers=headers)

    assert response.status_code == 200

    logs = response.json()["items"]

    assert len(logs) == 3

    datas = [log["login_at"] for log in logs]

    assert datas == sorted(datas, reverse=True)


def test_buscar_logs_de_multiplos_usuarios(client: TestClient) -> None:
    usuario1 = {
        "name": "Usuario 1",
        "email": "usuario1@teste.com",
        "password": "usuario1senha",
    }

    usuario2 = {
        "name": "Usuario 2",
        "email": "usuario2@teste.com",
        "password": "usuario2senha",
    }

    cadastro1 = client.post("/api/auth/register", json=usuario1)
    assert cadastro1.status_code == 201

    cadastro2 = client.post("/api/auth/register", json=usuario2)
    assert cadastro2.status_code == 201

    login1 = client.post(
        "/api/auth/login",
        json={
            "email": usuario1["email"],
            "password": usuario1["password"],
        },
    )
    assert login1.status_code == 200
    token = login1.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    login2 = client.post(
        "/api/auth/login",
        json={
            "email": usuario2["email"],
            "password": usuario2["password"],
        },
    )
    assert login2.status_code == 200

    response = client.get("/api/auth/logs", headers=headers)
    assert response.status_code == 200

    data = response.json()
    emails = [log["email"] for log in data["items"]]

    assert usuario1["email"] in emails
    assert usuario2["email"] in emails


def test_buscar_logs_com_pagina_negativa(client: TestClient) -> None:
    payload = {
        "name": "Teste pagina negativa",
        "email": "paginanegativa@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/auth/logs?page=-1", headers=headers)

    assert response.status_code == 400
    assert response.json()["detail"] == "A página deve ser maior ou igual a 1."


def test_buscar_logs_calculo_total_paginas(client: TestClient) -> None:
    payload = {
        "name": "Teste Total Paginas",
        "email": "total.paginas@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    credenciais = {
        "email": payload["email"],
        "password": payload["password"],
    }

    for _ in range(5):
        login = client.post("/api/auth/login", json=credenciais)
        assert login.status_code == 200

        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        logout = client.post(
            "/api/auth/logout",
            headers=headers,
        )
        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.get(
        "/api/auth/logs?limit=2",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 6
    assert data["limit"] == 2
    assert data["pages"] == 3
    assert len(data["items"]) == 2


def test_buscar_logs_ultima_pagina(client: TestClient) -> None:
    payload = {
        "name": "Teste Ultima Pagina",
        "email": "ultima.pagina@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    credenciais = {
        "email": payload["email"],
        "password": payload["password"],
    }

    for _ in range(3):
        login = client.post("/api/auth/login", json=credenciais)
        assert login.status_code == 200

        token = login.json()["access_token"]

        logout = client.post(
            "/api/auth/logout",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        "/api/auth/logs?page=2&limit=2",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 2
    assert data["limit"] == 2
    assert data["total"] == 4
    assert data["pages"] == 2
    assert len(data["items"]) == 2


def test_buscar_logs_retorna_apenas_registros_do_limite(client: TestClient) -> None:
    payload = {
        "name": "Teste Limite de Registros",
        "email": "limite.registros@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    credenciais = {
        "email": payload["email"],
        "password": payload["password"],
    }

    for _ in range(4):
        login = client.post("/api/auth/login", json=credenciais)
        assert login.status_code == 200

        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        logout = client.post(
            "/api/auth/logout",
            headers=headers,
        )
        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(
        "/api/auth/logs?limit=2",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 2
    assert data["total"] == 5
    assert len(data["items"]) == 2


def test_buscar_logs_total_consistente_entre_paginas(client: TestClient) -> None:
    payload = {
        "name": "Teste Total Consistente",
        "email": "total.consistente@teste.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    credenciais = {
        "email": payload["email"],
        "password": payload["password"],
    }

    for _ in range(5):
        login = client.post("/api/auth/login", json=credenciais)
        assert login.status_code == 200

        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        logout = client.post(
            "/api/auth/logout",
            headers=headers,
        )
        assert logout.status_code == 200

    login = client.post("/api/auth/login", json=credenciais)
    assert login.status_code == 200
    token = login.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    pagina1 = client.get(
        "/api/auth/logs?page=1&limit=2",
        headers=headers,
    )
    assert pagina1.status_code == 200

    pagina2 = client.get(
        "/api/auth/logs?page=2&limit=2",
        headers=headers,
    )
    assert pagina2.status_code == 200

    pagina3 = client.get(
        "/api/auth/logs?page=3&limit=2",
        headers=headers,
    )
    assert pagina3.status_code == 200

    dados1 = pagina1.json()
    dados2 = pagina2.json()
    dados3 = pagina3.json()

    assert dados1["total"] == 6
    assert dados2["total"] == 6
    assert dados3["total"] == 6

    assert len(dados1["items"]) == 2
    assert len(dados2["items"]) == 2
    assert len(dados3["items"]) == 2


def test_atualizar_proprio_nome(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me", json={"name": "Nome atualizado"}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Nome atualizado"
    assert response.json()["email"] == payload["email"]
    assert "password_hash" not in response.json()

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 200


def test_atualizar_propria_senha(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={
            "password": "NovaSenha123",
            "current_password": "Senha123456",
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == payload["name"]
    assert response.json()["email"] == payload["email"]
    assert "password_hash" not in response.json()

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 401

    login_antigo = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login_antigo.status_code == 401

    login_novo = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": "NovaSenha123"},
    )
    assert login_novo.status_code == 200


def test_atualizar_proprio_email(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me", json={"email": "novo@email.com"}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == payload["name"]
    assert response.json()["email"] == "novo@email.com"
    assert "password_hash" not in response.json()

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 200


def test_atualizar_proprio_nome_e_email(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={
            "name": "Nome atualizado",
            "email": "novo@email.com",
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Nome atualizado"
    assert response.json()["email"] == "novo@email.com"
    assert "password_hash" not in response.json()

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 200


def test_atualizar_nome_email_e_senha(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={
            "name": "Nome atualizado",
            "email": "novo@email.com",
            "password": "NovaSenha123",
            "current_password": "Senha123456",
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Nome atualizado"
    assert response.json()["email"] == "novo@email.com"
    assert "password_hash" not in response.json()

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 401

    login_antigo = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login_antigo.status_code == 401

    login_novo = client.post(
        "/api/auth/login",
        json={"email": "novo@email.com", "password": "NovaSenha123"},
    )
    assert login_novo.status_code == 200


def test_atualizar_email_ja_cadastrado(client: TestClient) -> None:
    usuario1 = {
        "name": "Usuario 1",
        "email": "usuario1@email.com",
        "password": "Senha123456",
    }

    usuario2 = {
        "name": "Usuario 2",
        "email": "usuario2@email.com",
        "password": "Senha123456",
    }

    cadastro1 = client.post("/api/auth/register", json=usuario1)
    assert cadastro1.status_code == 201

    cadastro2 = client.post("/api/auth/register", json=usuario2)
    assert cadastro2.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": usuario1["email"], "password": usuario1["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={"email": usuario2["email"]},
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email já cadastrado"


def test_atualizar_perfil_sem_token(client: TestClient) -> None:
    response = client.patch(
        "/api/auth/me",
        json={"name": "Nome não autorizado"},
    )

    assert response.status_code == 401


def test_atualizar_perfil_com_payload_vazio(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.patch(
        "/api/auth/me",
        json={},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_atualizar_perfil_com_nome_nulo(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.patch(
        "/api/auth/me",
        json={"name": None},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_atualizar_perfil_rejeita_id(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.patch(
        "/api/auth/me",
        json={"name": "Nome alterado", "id": "outro-id"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_atualizar_perfil_com_email_invalido(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.patch(
        "/api/auth/me",
        json={"email": "email-invalido"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_atualizar_perfil_com_senha_curta(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.patch(
        "/api/auth/me",
        json={"password": "1234567"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_atualizar_perfil_trata_integrity_error(
    client: TestClient,
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = {
        "name": "Usuario Teste",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    def falhar_commit() -> None:
        raise IntegrityError(
            "UPDATE users",
            {},
            Exception("unique constraint"),
        )

    monkeypatch.setattr(db, "commit", falhar_commit)

    response = client.patch(
        "/api/auth/me",
        json={"email": "novo@email.com"},
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email já cadastrado."


def test_atualizar_perfil_trata_erro_banco(
    client: TestClient,
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from sqlalchemy.exc import SQLAlchemyError

    payload = {
        "name": "Usuario Teste",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    def falhar_commit() -> None:
        raise SQLAlchemyError("Falha simulada no banco")

    monkeypatch.setattr(db, "commit", falhar_commit)

    response = client.patch(
        "/api/auth/me",
        json={"name": "Novo Nome"},
        headers=headers,
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Erro ao atualizar o cadastro."


def test_atualizar_senha_revoga_refresh_token(client: TestClient) -> None:
    payload = {
        "name": "Usuario",
        "email": "usuario@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    tokens = login.json()
    access_token = tokens["access_token"]
    refresh_token = tokens["refresh_token"]

    response = client.patch(
        "/api/auth/me",
        json={
            "password": "NovaSenha123",
            "current_password": "Senha123456",
        },
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 200

    refresh = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert refresh.status_code == 401


def test_atualizar_proprio_email_sem_alteracao(client: TestClient) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={"email": payload["email"]},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["email"] == payload["email"]

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 200


def test_usuario_nao_altera_cadastro_de_outro_usuario(
    client: TestClient,
) -> None:
    usuario1 = {
        "name": "Usuario 1",
        "email": "usuario1@email.com",
        "password": "Senha123456",
    }

    usuario2 = {
        "name": "Usuario 2",
        "email": "usuario2@email.com",
        "password": "Senha123456",
    }

    cadastro1 = client.post("/api/auth/register", json=usuario1)
    assert cadastro1.status_code == 201

    cadastro2 = client.post("/api/auth/register", json=usuario2)
    assert cadastro2.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": usuario1["email"], "password": usuario1["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={"name": "Nome alterado"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["email"] == usuario1["email"]

    consulta = client.get("/api/auth/me", headers=headers)

    assert consulta.status_code == 200
    assert consulta.json()["name"] == "Nome alterado"
    assert consulta.json()["email"] != usuario2["email"]


def test_atualizar_senha_com_senha_atual_incorreta(
    client: TestClient,
) -> None:
    payload = {
        "name": "Nome Original",
        "email": "original@email.com",
        "password": "Senha123456",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        json={
            "password": "NovaSenha123",
            "current_password": "SenhaErrada123",
        },
        headers=headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Senha atual incorreta."

    consulta = client.get("/api/auth/me", headers=headers)
    assert consulta.status_code == 200


def test_refresh_token_sucesso(client: TestClient) -> None:
    payload = {
        "name": "teste",
        "email": "teste@teste.com",
        "password": "teste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token_original = login.json()["refresh_token"]

    response = client.post(
        "/api/auth/refresh", json={"refresh_token": refresh_token_original}
    )

    assert response.status_code == 200

    dados = response.json()

    assert "access_token" in dados
    assert "refresh_token" in dados
    assert dados["token_type"] == "bearer"
    assert dados["access_token"] != login.json()["access_token"]
    assert dados["refresh_token"] != refresh_token_original


def test_refresh_token_reutilizado_apos_rotacao(client: TestClient) -> None:
    payload = {
        "name": "teste testudo",
        "email": "teste@teste.com",
        "password": "teste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token_original = login.json()["refresh_token"]

    primeira_renovacao = client.post(
        "/api/auth/refresh",
        json={
            "refresh_token": refresh_token_original,
        },
    )
    assert primeira_renovacao.status_code == 200

    dados_renovados = primeira_renovacao.json()
    novo_refresh_token = dados_renovados["refresh_token"]

    assert novo_refresh_token != refresh_token_original

    segunda_renovacao = client.post(
        "/api/auth/refresh", json={"refresh_token": refresh_token_original}
    )
    assert segunda_renovacao.status_code == 401

    terceira_renovacao = client.post(
        "/api/auth/refresh", json={"refresh_token": novo_refresh_token}
    )
    assert terceira_renovacao.status_code == 200


def test_refresh_token_invalido(client: TestClient) -> None:
    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": "token_invalido"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token inválido ou expirado"


def test_refresh_token_com_assinatura_invalida(client: TestClient) -> None:
    payload = {
        "name": "Usuario Teste",
        "email": "usuario@teste.com",
        "password": "SenhaTeste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]

    partes = refresh_token.split(".")
    assinatura = partes[2]
    caractere = "A" if assinatura[0] != "A" else "B"
    partes[2] = caractere + assinatura[1:]
    token_adulterado = ".".join(partes)

    response = client.post(
        "/api/auth/refresh", json={"refresh_token": token_adulterado}
    )
    assert response.status_code == 401


def test_refresh_token_expirado(client: TestClient) -> None:
    payload = {
        "name": "Teste",
        "email": "refresh.expirado@email.com",
        "password": "Senha123!",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]

    with patch("app.services.auth_service.decode_refresh_token") as mock_decode:
        mock_decode.side_effect = ValueError("Refresh token inválido ou expirado")

        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token inválido ou expirado"


def test_decode_refresh_token_expirado() -> None:
    from datetime import timedelta

    from app.security import create_refresh_token, decode_refresh_token

    token = create_refresh_token(
        data={
            "sub": "usuario-teste",
            "session_id": "sessao-teste",
        },
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(ValueError, match="Refresh token inválido ou expirado"):
        decode_refresh_token(token)


def test_refresh_token_com_access_token(client: TestClient) -> None:
    payload = {
        "name": "Teste",
        "email": "refresh.access@email.com",
        "password": "Senha123!",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    access_token = login.json()["access_token"]

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": access_token},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token inválido ou expirado"


def test_refresh_token_de_outro_usuario(client: TestClient) -> None:
    usuario_a = {
        "name": "Usuario A",
        "email": "usuario.a@email.com",
        "password": "Senha123!",
    }
    usuario_b = {
        "name": "Usuario B",
        "email": "usuario.b@email.com",
        "password": "Senha123!",
    }

    cadastro_a = client.post("/api/auth/register", json=usuario_a)
    cadastro_b = client.post("/api/auth/register", json=usuario_b)

    assert cadastro_a.status_code == 201
    assert cadastro_b.status_code == 201

    login_a = client.post(
        "/api/auth/login",
        json={
            "email": usuario_a["email"],
            "password": usuario_a["password"],
        },
    )
    login_b = client.post(
        "/api/auth/login",
        json={
            "email": usuario_b["email"],
            "password": usuario_b["password"],
        },
    )

    assert login_a.status_code == 200
    assert login_b.status_code == 200

    refresh_token_a = login_a.json()["refresh_token"]

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token_a},
    )

    assert response.status_code == 200

    dados = response.json()
    assert "access_token" in dados
    assert "refresh_token" in dados
    assert dados["refresh_token"] != refresh_token_a


def test_refresh_token_revogado(
    client: TestClient,
    db: Session,
) -> None:
    import hashlib
    from datetime import UTC, datetime

    from app.models import RefreshToken

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": "refresh.revogado@email.com",
            "password": "Senha123!",
        },
    )
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": "refresh.revogado@email.com",
            "password": "Senha123!",
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()

    registro = (
        db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    )
    assert registro is not None

    registro.revoked_at = datetime.now(UTC)
    db.commit()

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401


def test_refresh_token_com_sessao_expirada(
    client: TestClient,
    db: Session,
) -> None:
    import hashlib
    from datetime import UTC, datetime, timedelta

    from app.models import AccessLog, RefreshToken
    from app.security import decode_refresh_token

    email = "refresh.sessao.expirada@email.com"
    senha = "Senha123!"

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": email,
            "password": senha,
        },
    )
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": senha,
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()

    _, session_id = decode_refresh_token(refresh_token)

    sessao = db.query(AccessLog).filter(AccessLog.session_id == session_id).first()
    assert sessao is not None

    sessao.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db.commit()

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401

    novo_login = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": senha,
        },
    )
    assert novo_login.status_code == 200

    db.refresh(sessao)

    registro_token = (
        db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    )

    assert registro_token is not None
    assert registro_token.revoked_at is not None
    assert sessao.logout_at is not None


def test_refresh_token_expirado_no_banco(
    client: TestClient,
    db: Session,
) -> None:
    from datetime import UTC, datetime, timedelta

    from app.models import RefreshToken
    from app.security import hash_refresh_token

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": "refresh.banco.expirado@email.com",
            "password": "Senha123!",
        },
    )
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": "refresh.banco.expirado@email.com",
            "password": "Senha123!",
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]

    registro = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == hash_refresh_token(refresh_token))
        .first()
    )
    assert registro is not None

    registro.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db.commit()

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token expirado"


def test_refresh_token_com_sessao_inexistente(
    client: TestClient,
    db: Session,
) -> None:
    from app.models import AccessLog
    from app.security import decode_refresh_token

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": "refresh.sessao.inexistente@email.com",
            "password": "Senha123!",
        },
    )
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": "refresh.sessao.inexistente@email.com",
            "password": "Senha123!",
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    user_id, session_id = decode_refresh_token(refresh_token)

    sessao = (
        db.query(AccessLog)
        .filter(
            AccessLog.session_id == session_id,
            AccessLog.user_id == user_id,
        )
        .first()
    )
    assert sessao is not None

    db.delete(sessao)
    db.commit()

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Sessão encerrada ou inválida"


def test_refresh_token_com_sessao_revogada(
    client: TestClient,
    db: Session,
) -> None:
    from datetime import UTC, datetime

    from app.models import AccessLog
    from app.security import decode_refresh_token

    payload = {
        "name": "Teste",
        "email": "refresh.sessao.revogada@email.com",
        "password": "Senha123!",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    user_id, session_id = decode_refresh_token(refresh_token)

    sessao = (
        db.query(AccessLog)
        .filter(
            AccessLog.session_id == session_id,
            AccessLog.user_id == user_id,
        )
        .first()
    )
    assert sessao is not None
    assert sessao.logout_at is None

    sessao.logout_at = datetime.now(UTC)
    db.commit()

    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Sessão encerrada ou inválida"


def test_refresh_token_com_datas_timezone_aware(
    client: TestClient,
    db: Session,
) -> None:
    from datetime import UTC
    from types import SimpleNamespace

    from app.models import RefreshToken
    from app.security import decode_refresh_token, hash_refresh_token

    cadastro = client.post(
        "/api/auth/register",
        json={
            "name": "Teste",
            "email": "refresh.timezone@email.com",
            "password": "Senha123!",
        },
    )
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": "refresh.timezone@email.com",
            "password": "Senha123!",
        },
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    _, session_id = decode_refresh_token(refresh_token)

    stored_token = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == hash_refresh_token(refresh_token))
        .first()
    )
    assert stored_token is not None

    active_session = (
        db.query(AccessLog).filter(AccessLog.session_id == session_id).first()
    )
    assert active_session is not None

    token_simulado = SimpleNamespace(
        id=stored_token.id,
        expires_at=stored_token.expires_at.replace(tzinfo=UTC),
    )

    sessao_simulada = SimpleNamespace(
        expires_at=active_session.expires_at.replace(tzinfo=UTC),
    )

    with (
        patch(
            "app.services.auth_service.get_refresh_token",
            return_value=token_simulado,
        ),
        patch(
            "app.services.auth_service.get_active_session_by_id",
            return_value=sessao_simulada,
        ),
    ):
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


def test_decode_refresh_token_com_tipo_incorreto() -> None:
    from datetime import timedelta

    import pytest

    from app.security import create_access_token, decode_refresh_token

    token = create_access_token(
        data={
            "sub": "usuario-teste",
            "session_id": "sessao-teste",
        },
        expires_delta=timedelta(minutes=5),
    )

    with pytest.raises(
        ValueError,
        match="Refresh token inválido ou expirado",
    ):
        decode_refresh_token(token)


def test_refresh_token_erro_integridade_no_commit(
    client: TestClient,
    db: Session,
) -> None:
    payload = {
        "name": "teste",
        "email": "integridade@teste.com",
        "password": "teste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]

    with patch.object(
        db,
        "commit",
        side_effect=IntegrityError(
            "statement",
            {},
            Exception("erro simulado"),
        ),
    ):
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Erro ao renovar os tokens."


def test_refresh_token_erro_banco_no_commit(
    client: TestClient,
    db: Session,
) -> None:
    from sqlalchemy.exc import SQLAlchemyError

    payload = {
        "name": "teste",
        "email": "erro.banco@teste.com",
        "password": "teste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]

    with patch.object(
        db,
        "commit",
        side_effect=SQLAlchemyError("erro simulado"),
    ):
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Erro ao renovar os tokens."


def test_refresh_token_update_condicional_entre_sessoes(tmp_path: Path) -> None:
    from datetime import UTC, datetime
    from typing import cast

    from sqlalchemy import create_engine, update
    from sqlalchemy.engine import CursorResult
    from sqlalchemy.orm import Session

    from app.database import Base
    from app.models import RefreshToken

    database_path = tmp_path / "refresh_concorrencia.db"
    engine = create_engine(f"sqlite:///{database_path.as_posix()}")

    Base.metadata.create_all(bind=engine)

    try:
        with Session(engine) as db1, Session(engine) as db2:
            token = RefreshToken(
                user_id="usuario-teste",
                session_id="sessao-teste",
                token_hash="hash-teste-concorrencia",
                expires_at=datetime.now(UTC).replace(tzinfo=None),
            )
            db1.add(token)
            db1.commit()
            token_id = token.id

            agora = datetime.now(UTC).replace(tzinfo=None)

            resultado1 = cast(
                CursorResult[Any],
                db1.execute(
                    update(RefreshToken)
                    .where(
                        RefreshToken.id == token_id,
                        RefreshToken.revoked_at.is_(None),
                    )
                    .values(revoked_at=agora)
                ),
            )
            db1.commit()

            resultado2 = cast(
                CursorResult[Any],
                db2.execute(
                    update(RefreshToken)
                    .where(
                        RefreshToken.id == token_id,
                        RefreshToken.revoked_at.is_(None),
                    )
                    .values(revoked_at=agora)
                ),
            )
            db2.commit()

            assert resultado1.rowcount == 1
            assert resultado2.rowcount == 0
    finally:
        engine.dispose()


def test_refresh_token_update_condicional_sem_linhas_afetadas(
    client: TestClient,
    db: Session,
) -> None:
    from sqlalchemy.sql import Executable

    payload = {
        "name": "teste",
        "email": "rowcount@teste.com",
        "password": "teste123",
    }

    cadastro = client.post("/api/auth/register", json=payload)
    assert cadastro.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200

    refresh_token = login.json()["refresh_token"]
    execute_original = db.execute

    def execute_simulado(
        statement: Executable,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        if getattr(statement, "is_update", False):
            tabela = getattr(statement, "table", None)

            if tabela is not None and tabela.name == "refresh_tokens":

                class ResultadoSimulado:
                    rowcount = 0

                return ResultadoSimulado()

        return execute_original(statement, *args, **kwargs)

    with patch.object(db, "execute", side_effect=execute_simulado):
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token inválido ou revogado."
