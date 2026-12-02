from datetime import datetime

import pytest

from app.models import User
from app.schemas import (
    AccessLogPaginationResponse,
    AccessLogResponse,
    MessageResponse,
    Token,
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
)


def test_user_create_valido():
    usuario = UserCreate(name="teste", email="teste@email.com", password="12345678")

    assert usuario.name == "teste"
    assert usuario.email == "teste@email.com"
    assert usuario.password == "12345678"


def test_user_create_senha_curta():
    with pytest.raises(ValueError):
        UserCreate(name="teste", email="teste@email.com", password="1234567")


def test_user_create_email_invalido():
    with pytest.raises(ValueError):
        UserCreate(name="teste", email="testedemais", password="12345678")


def test_user_create_sem_nome():
    with pytest.raises(ValueError):
        UserCreate.model_validate({"email": "teste@teste.com", "password": "12345678"})


def test_user_update_apenas_nome():
    usuario = UserUpdate(name="Novo nome")
    assert usuario.name == "Novo nome"


def test_user_update_apenas_email():
    usuario = UserUpdate(email="novo@email.com")
    assert usuario.email == "novo@email.com"


def test_user_update_apenas_senha():
    usuario = UserUpdate(
        password="12345678",
        current_password="SenhaAtual123",
    )

    assert usuario.password == "12345678"
    assert usuario.current_password == "SenhaAtual123"


def test_user_update_varios_campos():
    usuario = UserUpdate(
        name="Novo nome",
        email="novo@email.com",
        password="12345678",
        current_password="SenhaAtual123",
    )

    assert usuario.name == "Novo nome"
    assert usuario.email == "novo@email.com"
    assert usuario.password == "12345678"
    assert usuario.current_password == "SenhaAtual123"


def test_user_update_payload_vazio():
    with pytest.raises(ValueError):
        UserUpdate.model_validate({})


def test_user_update_nome_nulo():
    with pytest.raises(ValueError):
        UserUpdate(name=None)


def test_user_update_email_nulo():
    with pytest.raises(ValueError):
        UserUpdate(email=None)


def test_user_update_senha_nula():
    with pytest.raises(ValueError):
        UserUpdate(password=None)


def test_user_update_senha_curta():
    with pytest.raises(ValueError):
        UserUpdate(password="1234567")


def test_user_update_rejeita_id():
    with pytest.raises(ValueError):
        UserUpdate.model_validate({"name": "Novo nome", "id": "123"})


def test_user_update_senha_sem_senha_atual():
    with pytest.raises(ValueError, match="Informe a senha atual"):
        UserUpdate(password="NovaSenha123")


def test_user_update_senha_atual_sem_nova_senha():
    with pytest.raises(ValueError, match="só deve ser informada"):
        UserUpdate(current_password="SenhaAtual123")


def test_user_login_valido():
    usuario = UserLogin(email="teste@email.com", password="12345678")

    assert usuario.email == "teste@email.com"
    assert usuario.password == "12345678"


def test_user_login_email_invalido():
    with pytest.raises(ValueError):
        UserLogin(email="testeemailerrado", password="12345678")


def test_user_login_senha_curta():
    with pytest.raises(ValueError):
        UserLogin(email="teste@email.com", password="1234567")


def test_user_login_email_ausente():
    with pytest.raises(ValueError):
        UserLogin.model_validate({"password": "12345678"})


def test_user_login_senha_ausente():
    with pytest.raises(ValueError):
        UserLogin.model_validate({"email": "teste@email.com"})


def test_user_response_valido():
    usuario = User(
        id="123",
        name="teste",
        email="teste@teste.com",
        password_hash="hash-da-senha",
        created_at=datetime(2026, 10, 8, 10, 30),
    )

    resposta = UserResponse.model_validate(usuario)

    assert resposta.id == "123"
    assert resposta.name == "teste"
    assert resposta.email == "teste@teste.com"
    assert resposta.created_at == datetime(2026, 10, 8, 10, 30)


def test_user_response_nao_expoe_senha():
    usuario = User(
        id="123",
        name="teste",
        email="teste@teste.com",
        password_hash="senha-super-secreta",
        created_at=datetime(2026, 10, 8, 10, 30),
    )

    resposta = UserResponse.model_validate(usuario)

    assert not hasattr(resposta, "password_hash")


def test_user_response_email_ausente():
    with pytest.raises(ValueError):
        UserResponse.model_validate(
            {
                "id": "123",
                "name": "teste",
                "created_at": datetime(2026, 10, 8, 10, 30),
            }
        )


def test_token_valido():
    token = Token(
        access_token="meu-token-123",
        refresh_token="meu-refresh-token-123",
        token_type="bearer",
    )

    assert token.access_token == "meu-token-123"
    assert token.refresh_token == "meu-refresh-token-123"
    assert token.token_type == "bearer"


def test_token_access_token_ausente():
    with pytest.raises(ValueError):
        Token.model_validate({"token_type": "bearer"})


def test_token_token_type_ausente():
    with pytest.raises(ValueError):
        Token.model_validate({"access_token": "meu-token-123"})


def test_message_response_valido():
    resposta = MessageResponse(message="Usuario criado com sucesso")

    assert resposta.message == "Usuario criado com sucesso"


def test_message_response_mensagem_ausente():
    with pytest.raises(ValueError):
        MessageResponse.model_validate({})


def test_access_log_response_valido():
    resposta = AccessLogResponse(
        name="teste",
        email="teste@email.com",
        login_at=datetime(2026, 10, 8, 10, 30),
        logout_at=datetime(2026, 10, 8, 11, 30),
    )

    assert resposta.name == "teste"
    assert resposta.email == "teste@email.com"
    assert resposta.login_at == datetime(2026, 10, 8, 10, 30)
    assert resposta.logout_at == datetime(2026, 10, 8, 11, 30)


def test_access_log_response_valido_sem_logout():
    resposta = AccessLogResponse(
        name="teste",
        email="teste@email.com",
        login_at=datetime(2026, 10, 8, 10, 30),
        logout_at=None,
    )

    assert resposta.logout_at is None


def test_access_log_pagination_response_valido():
    resposta = AccessLogPaginationResponse(
        items=[
            AccessLogResponse(
                name="teste",
                email="teste@teste.com",
                login_at=datetime(2026, 10, 8, 10, 30),
                logout_at=datetime(2026, 10, 8, 11, 30),
            )
        ],
        page=1,
        limit=10,
        total=1,
        pages=1,
    )

    assert resposta.items[0].name == "teste"
    assert resposta.items[0].email == "teste@teste.com"
    assert resposta.items[0].login_at == datetime(2026, 10, 8, 10, 30)
    assert resposta.items[0].logout_at == datetime(2026, 10, 8, 11, 30)

    assert resposta.page == 1
    assert resposta.limit == 10
    assert resposta.total == 1
    assert resposta.pages == 1


def test_access_log_pagination_response_valido_lista_vazia():
    resposta = AccessLogPaginationResponse(
        items=[],
        page=1,
        limit=10,
        total=0,
        pages=0,
    )

    assert resposta.items == []

    assert resposta.page == 1
    assert resposta.limit == 10
    assert resposta.total == 0
    assert resposta.pages == 0


def test_access_log_pagination_response_pages_ausente():
    with pytest.raises(ValueError):
        AccessLogPaginationResponse.model_validate(
            {
                "items": [],
                "page": 1,
                "limit": 10,
                "total": 1,
            }
        )


def test_access_log_pagination_response_dado_errado():
    with pytest.raises(ValueError):
        AccessLogPaginationResponse(
            items=[
                AccessLogResponse(
                    name="teste",
                    email="testedoemailerrado",
                    login_at=datetime(2026, 10, 8, 10, 30),
                    logout_at=datetime(2026, 10, 8, 11, 30),
                )
            ],
            page=1,
            limit=10,
            total=1,
            pages=1,
        )
