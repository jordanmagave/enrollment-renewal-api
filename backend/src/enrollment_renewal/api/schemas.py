from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class StartAuthenticationRequest(BaseModel):
    cpf: str = Field(max_length=20)


class StartAuthenticationResponse(BaseModel):
    masked_phone: str


class VerifyCodeRequest(BaseModel):
    cpf: str = Field(max_length=20)
    code: str = Field(max_length=10)


class VerifyCodeResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105  OAuth scheme name, not a secret
    expires_in: int


class ChargeItem(BaseModel):
    enrollment_id: str
    student_name: str
    class_group: str
    original_amount: Decimal
    discount: Decimal
    discounted_amount: Decimal
    slip_available: bool


class ChargeListResponse(BaseModel):
    school_year: int
    discount_valid_until: date
    days_left: int
    discount_active: bool
    total_original: Decimal
    total_discounted: Decimal
    total_savings: Decimal
    items: list[ChargeItem]


class ErrorResponse(BaseModel):
    code: str
    message: str
    support_link: str = ""
