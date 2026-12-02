from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8)

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo para atualização.")

        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Os campos enviados não podem ser nulos.")

        return self


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


class MessageResponse(BaseModel):
    message: str


class AccessLogResponse(BaseModel):
    name: str
    email: EmailStr
    login_at: datetime
    logout_at: datetime | None

    model_config = {"from_attributes": True}


class AccessLogPaginationResponse(BaseModel):
    items: list[AccessLogResponse]
    page: int
    limit: int
    total: int
    pages: int


class RefreshRequest(BaseModel):
    refresh_token: str
