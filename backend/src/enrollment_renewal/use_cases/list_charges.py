from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from enrollment_renewal.domain.campaign import Campaign
from enrollment_renewal.domain.models import Charge, Service
from enrollment_renewal.ports.clock import Clock
from enrollment_renewal.ports.repository import EnrollmentRepository


@dataclass(frozen=True, slots=True)
class ChargeSummary:
    charges: list[Charge]
    school_year: int
    discount_valid_until: date
    days_left: int
    discount_active: bool

    @property
    def total_original(self) -> Decimal:
        return sum((c.original_amount for c in self.charges), Decimal("0"))

    @property
    def total_discounted(self) -> Decimal:
        return sum((c.discounted_amount for c in self.charges), Decimal("0"))

    @property
    def total_savings(self) -> Decimal:
        return self.total_original - self.total_discounted


@dataclass(frozen=True, slots=True)
class ListCharges:
    repository: EnrollmentRepository
    campaign: Campaign
    clock: Clock
    school_year: int

    def run(self, guardian_ids: tuple[str, ...], service: Service) -> ChargeSummary:
        today = self.clock.today()
        charges = self.repository.list_charges(guardian_ids, service)

        # The real deadline comes per charge from the school-management system. The
        # configured value is only a fallback for when no charge carries a date.
        deadlines = [c.discount_valid_until for c in charges if c.discount_valid_until]
        campaign = Campaign(discount_valid_until=min(deadlines)) if deadlines else self.campaign

        return ChargeSummary(
            charges=charges,
            school_year=self.school_year,
            discount_valid_until=campaign.discount_valid_until,
            days_left=campaign.days_left(today),
            discount_active=campaign.active(today),
        )
