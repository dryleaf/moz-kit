# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Mozambican identity, tax, banking, and vehicle identifier utilities.

Important: All validators in ``mozkit.identity`` perform format, structural, and
mathematical checksum checks only—not government registry verification.
"""

# pylint: disable=duplicate-code

from mozkit.identity.constants import PROVINCE_PLATE_CODES, DocumentKind, VerificationStatus
from mozkit.identity.maskers import (
    BIMasker,
    DIREMasker,
    NIBMasker,
    NUITMasker,
    PlateMasker,
)
from mozkit.identity.models import (
    DocumentVerificationRequest,
    DocumentVerificationResult,
    MozBI,
    MozDIRE,
    MozNIB,
    MozNUIT,
    MozPlate,
)
from mozkit.identity.protocols import DocumentValidator, DocumentVerificationPort
from mozkit.identity.validators import (
    BIValidator,
    DIREValidator,
    NIBValidator,
    NUITValidator,
    PlateValidator,
    extract_bank_code,
)

__all__ = [
    "PROVINCE_PLATE_CODES",
    "BIMasker",
    "BIValidator",
    "DIREMasker",
    "DIREValidator",
    "DocumentKind",
    "DocumentValidator",
    "DocumentVerificationPort",
    "DocumentVerificationRequest",
    "DocumentVerificationResult",
    "MozBI",
    "MozDIRE",
    "MozNIB",
    "MozNUIT",
    "MozPlate",
    "NIBMasker",
    "NIBValidator",
    "NUITMasker",
    "NUITValidator",
    "PlateMasker",
    "PlateValidator",
    "VerificationStatus",
    "extract_bank_code",
]
