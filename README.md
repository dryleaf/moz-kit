# moz-kit

Zero-dependency, strictly typed, interface-led Python library providing domain value objects, format validators, formatters, PII maskers, and service contracts for software targeting Mozambique.

- **Runtime dependencies:** None (`[]` — Python 3.11+ standard library only)
- **License:** MIT
- **Typing:** PEP 561 (`py.typed`), `mypy --strict`, `pyright strict`
- **Architecture:** Frozen slotted dataclasses, `StrEnum` constants in `constants.py`, `typing.Protocol` ports, and lazy `entry_points` discovery (`"mozkit.providers"`)

> **Important Disclaimer:** Validators in `mozkit.identity` perform **format, structural, and mathematical checksum checks only**. They do **not** verify document existence, ownership, or status against Mozambican government registries (DNIC, AT, SENAMI, INATRO) or the Bank of Mozambique. Likewise, mobile carrier lookup reflects only the originally issued INCM prefix and does not guarantee current operator due to number portability.

---

## Installation

```bash
uv add moz-kit
```

Optional extras (not imported by core modules):

```bash
uv add "moz-kit[pydantic]"
uv add "moz-kit[httpx2]"
uv add "moz-kit[all]"
```

---

## Quickstart

### Telecom (`mozkit.telecom`)

```python
from mozkit.telecom import (
    DefaultPhoneMasker,
    DisplayFormatter,
    MozPhoneParser,
    PhoneFormatStyle,
    WhatsAppLinkBuilder,
)

phone = MozPhoneParser().parse("+258 84 123-4567")
print(phone.e164)  # +258841234567
print(DisplayFormatter().format(phone, style=PhoneFormatStyle.LOCAL))  # 84 123 4567
print(DefaultPhoneMasker().mask(phone))  # +258 84 *** 4567
print(WhatsAppLinkBuilder().build(phone, message="Olá, encontrei o seu BI!"))
```

### Identity (`mozkit.identity`)

*Format/structure/checksum validation only — not government registry verification.*

```python
from mozkit.identity import (
    BIMasker,
    BIValidator,
    NIBValidator,
    PlateValidator,
    extract_bank_code,
)

bi_res = BIValidator().validate("1101-0012-3456b")
assert bi_res.is_valid and bi_res.normalized is not None
print(BIMasker().mask(bi_res.normalized))  # 1101******56B

nib = "000100000012345678940"
assert NIBValidator().validate(nib).is_valid  # ISO 7064 Mod 97-10
print(extract_bank_code(nib))  # 0001

plate_res = PlateValidator().validate("abm-123-mc")
assert plate_res.is_valid and plate_res.normalized is not None
print(plate_res.normalized.formatted)  # ABM 123 MC
```

### Finance (`mozkit.finance`)

All monetary, fee, and tax math uses exact `decimal.Decimal` — never `float`.

```python
from decimal import Decimal

from mozkit.finance import (
    FeeTier,
    Money,
    MoneyFormatStyle,
    MznDisplayFormatter,
    TieredFeeCalculator,
    VatCalculator,
)

amount = Money.mzn("1250.00")
print(MznDisplayFormatter().format(amount, style=MoneyFormatStyle.PT))  # 1 250,00 MT
print(MznDisplayFormatter().format(amount, style=MoneyFormatStyle.ISO))  # MZN 1,250.00

vat = VatCalculator().add_tax(Money.mzn("1000.00"))  # Default: 16% MZ IVA
print(vat.gross)  # Money(amount=Decimal('1160.00'), currency='MZN')

fees = TieredFeeCalculator(
    [
        FeeTier(
            min_amount=Decimal("0"),
            max_amount=None,
            flat_fee=Decimal("10.00"),
            percentage_rate=Decimal("0.01"),
        )
    ]
)
print(fees.calculate(amount))  # Money(amount=Decimal('22.50'), currency='MZN')
```

### Geography & Time (`mozkit.geo`, `mozkit.time`)

```python
from datetime import datetime

from mozkit.geo import InMemoryLocationRepository
from mozkit.time import UTC_TZ, FixedClock, to_maputo

repo = InMemoryLocationRepository()
province = repo.get_province_by_slug("Zambézia")
assert province is not None and province.code == "MZ-Q"
print(len(repo.list_provinces()))  # 11 official subdivisions (ISO 3166-2:MZ)

clock = FixedClock(datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ))
print(to_maputo(clock.now_utc()).isoformat())  # 2026-12-29T12:00:00+02:00
```

### Payments & Notifications (`mozkit.payments`, `mozkit.notifications`)

Core ships protocols, immutable DTOs, cryptographic OTP helpers, bilingual templates, and deterministic in-memory test doubles. No vendor SDKs or HTTP clients live in `moz-kit`.

```python
from datetime import timedelta

from mozkit.finance import Money
from mozkit.notifications import (
    DictTemplateRenderer,
    HashedOtpVerifier,
    InMemoryMessageSender,
    Locale,
    MessageSender,
    NotificationMessage,
)
from mozkit.payments import (
    CollectionRequest,
    IdempotencyKey,
    InMemoryPaymentProvider,
    PaymentProvider,
)
from mozkit.telecom import MozPhoneParser


async def demo() -> None:
    phone = MozPhoneParser().parse("841234567")

    payments: PaymentProvider = InMemoryPaymentProvider()
    receipt = await payments.collect(
        CollectionRequest(
            idempotency_key=IdempotencyKey("order-001"),
            amount=Money.mzn("250.00"),
            payer_phone=phone,
            reference="ORDER-001",
        )
    )
    print(receipt.transaction_id, receipt.status)

    renderer = DictTemplateRenderer(
        {"otp": {Locale.PT: "Código: {code}", Locale.EN: "Code: {code}"}}
    )
    issued = HashedOtpVerifier().create_challenge(
        recipient=phone.e164,
        ttl=timedelta(minutes=5),
    )
    sender: MessageSender = InMemoryMessageSender()
    await sender.send(
        NotificationMessage(
            recipient=phone.e164,
            body=renderer.render("otp", locale=Locale.PT, context={"code": issued.code}),
        )
    )
```

### Extending with `moz-kit-pro`

Proprietary live adapters (M-Pesa, e-Mola, mKesh, SMS/WhatsApp gateways, external KYC APIs) live in separate packages declaring entry points under `"mozkit.providers"`:

```toml
[project.entry-points."mozkit.providers"]
mpesa = "moz_kit_pro.payments.mpesa:build_provider"
```

Discover plugins lazily via `mozkit.PluginRegistry` and validate custom adapters against the reusable suites in `tests/contracts/payment_provider.py` and `tests/contracts/message_sender.py`.

---

## Development & Quality Gates

```bash
uv sync
uv run --locked pre-commit install

uv lock --check
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src tests
uv run --locked pyright
uv run --locked pylint src tests
uv run --locked pytest --cov=mozkit --cov-fail-under=100
```

## License

MIT — see [LICENSE](LICENSE).
