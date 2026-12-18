# SPDX-License-Identifier: GPL-3.0-or-later
"""Applied Commons calculation library: tested engineering methods shared by the build packs."""
from . import aquaculture, fasteners, report, statics, timber, wind  # noqa: F401  (registers the methods)
from .method import FIELDS, METHODS, OutOfScope  # noqa: F401
from . import explained  # noqa: F401,E402  (titles, equations and worked examples)

VERSION = "1"
