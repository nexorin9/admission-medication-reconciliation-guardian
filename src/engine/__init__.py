# Engine module
from src.engine.continuity_rules import (
    ChronicDiseaseCategory,
    ImportanceLevel,
    ATC_CATEGORY_MAP,
    CONTINUITY_RULES,
    get_chronic_category_by_atc,
    get_importance_level,
    is_chronic_drug,
)
from src.engine.comparison import (
    DrugMatch,
    ComparisonResult,
    MedicationComparator,
    _normalize_dosage,
    _is_same_drug,
)
from src.engine.result_builder import (
    build_report,
    calculate_alert_level,
    calculate_reconciliation_score,
)
