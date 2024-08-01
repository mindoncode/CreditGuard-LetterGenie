class QDRANTVECTORDBCONFIG:
    HUGGINGFACE_EMBEDDINGS = "sentence-transformers/all-mpnet-base-v2"
    GREETINGS_INTRO_COLLECTION = "test-dispute-letter"
    USER_INSTRUCTIONS_COLLECTION = "user-instructions-samples"
    FCRA_STATUTES_COLLECTION = "fcra-statutes-samples"
    FCRA_STATUTES_WITH_616_617_COLLECTION = "all-fcra-with-616-617-statutes-documents"
    FCRA_STATUTES_WITHOUT_616_617_COLLECTION = "without-616-617-fcra-statutes-documents"
    VECTORDB_LOCAL_STORAGE_PATH = "/code/app/resources/"
    IN_MEMORY_STORAGE = ":memory:"
    ON_DISK_STORAGE = "on-disk"


class OPENAICONFIG:
    GPT4_TURBO_MODEL = "gpt-4-turbo"
    GPT4_O_MODEL = "gpt-4o"
    GPT3_5_MODEL = "gpt-3.5-turbo-16k"


class RESOURCES:
    FCRA_STATUTE_ASSIGNMENTS_DOCX = r"G:\Upwork - AI\Order 04 - Vince\Dispute Letter\resources\AIIDPRO Dispute Creation Framework\FCRA Statute Assignments for Credit Dispute Reasons.docx"


class DISPUTELETTERCONFIG:
    TOP_TIER_PLAN = "top-tier"
    GENERAL_PLAN = "general-plan"
    TEMPERATURE_GREETINGS_AND_INTRO = 0.5
    TEMPERATURE_RELEVANT_FCRA_STATUTES = 0.45
    TEMPERATURE_USER_INSTRUCTIONS = 0.4
    TEMPERATURE_ASSERTIVENESS_ESCALATION = 0.5
    TEMPERATURE_ENCLOSURES_AND_CLOSING = 0.7
    TEMPERATURE_DISPUTE_LETTER_SUBJECT = 0.75
    TEMPERATURE_TONE_CHANGE = 0.35


class FILES:
    DISPUTE_LETTER_SECTIONS_PATH = "others/dispute_letter_by_sections.json"
