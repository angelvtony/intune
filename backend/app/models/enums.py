from enum import StrEnum


class SourceType(StrEnum):
    """Authoritative ingestion source for a fleet record."""

    INTUNE_GRAPH = "intune_graph"
    CSV_IMPORT = "csv_import"
    EXCEL_IMPORT = "excel_import"


class BatchStatus(StrEnum):
    """Lifecycle state of a synchronization or file-import batch."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    COMPLETED_WITH_ERRORS = "completed_with_errors"
    FAILED = "failed"


class IdentityReviewStatus(StrEnum):
    """Confidence status of canonical device identity correlation."""

    VERIFIED = "verified"
    NEEDS_REVIEW = "needs_review"
    AMBIGUOUS = "ambiguous"


class CorrelationConfidence(StrEnum):
    """Confidence level linking a source record to a canonical entity."""

    AUTHORITATIVE = "authoritative"
    HIGH = "high"
    AMBIGUOUS = "ambiguous"
    UNCORRELATED = "uncorrelated"


class DeviceManagementState(StrEnum):
    """Normalized management state for an enrolled Windows endpoint."""

    MANAGED = "managed"
    RETIRED = "retired"
    WIPED = "wiped"
    UNMANAGED = "unmanaged"
    UNKNOWN = "unknown"


class DeviceComplianceState(StrEnum):
    """Normalized compliance posture reported by the source."""

    COMPLIANT = "compliant"
    NONCOMPLIANT = "noncompliant"
    IN_GRACE_PERIOD = "in_grace_period"
    CONFIG_MANAGER = "config_manager"
    UNKNOWN = "unknown"


class DeviceOwnershipType(StrEnum):
    """Normalized device ownership classification."""

    CORPORATE = "corporate"
    PERSONAL = "personal"
    UNKNOWN = "unknown"


class PatchClassification(StrEnum):
    """Normalized Windows update classification."""

    SECURITY = "security"
    CUMULATIVE = "cumulative"
    CRITICAL = "critical"
    FEATURE = "feature"
    DRIVER = "driver"
    OTHER = "other"


class PatchSeverity(StrEnum):
    """Normalized patch severity rating."""

    CRITICAL = "critical"
    IMPORTANT = "important"
    MODERATE = "moderate"
    LOW = "low"
    UNSPECIFIED = "unspecified"


class PatchInstallStatus(StrEnum):
    """Normalized installation state for a device-to-patch pair."""

    INSTALLED = "installed"
    PENDING = "pending"
    DOWNLOADING = "downloading"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"
