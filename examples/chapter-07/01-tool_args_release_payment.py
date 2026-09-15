# tool_args_release_payment.py: strict argument validation for a Tier 3 tool
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

class ReleaseJustification(str, Enum):
    FALSE_POSITIVE = "false_positive"
    KYC_RECONFIRMED = "kyc_reconfirmed"
    SANCTIONS_DELISTED = "sanctions_delisted"
    REGULATORY_EXEMPTION = "regulatory_exemption"
    DUPLICATE_HIT = "duplicate_hit"

class ReleasePaymentArgs(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    case_id: UUID
    payment_id: UUID
    amount: Decimal = Field(gt=0, le=Decimal("1000000"))
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    justification: ReleaseJustification
    confirm: bool

    @model_validator(mode="after")
    def _checks(self):
        if not self.confirm:
            raise ValueError("confirm flag required for release_payment")
        return self

# Inside the wrapper, parsing replaces all hand-rolled validation:
def handle_release_payment(raw_args: dict, claims: dict) -> dict:
    args = ReleasePaymentArgs.model_validate(raw_args)  # raises on any drift
    ...
