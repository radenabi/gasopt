"""Gas optimization patterns package."""
from .storage import STORAGE_PATTERNS
from .loops import LOOP_PATTERNS
from .memory import MEMORY_PATTERNS
from .errors import ERROR_PATTERNS
from .general import GENERAL_PATTERNS

ALL_PATTERNS = STORAGE_PATTERNS + LOOP_PATTERNS + MEMORY_PATTERNS + ERROR_PATTERNS + GENERAL_PATTERNS
