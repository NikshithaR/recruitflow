class InvalidFileFormatError(Exception):
    def __init__(self, filename: str, message: str = None):
        self.filename = filename
        self.message = message or f"Unsupported file type for file: {filename}"
        super().__init__(self.message)

class FileTooLargeError(Exception):
    def __init__(self, filename: str, max_mb: float = 5.0):
        self.filename = filename
        self.max_mb = max_mb
        self.message = f"File {filename} is too large. Maximum size allowed is {max_mb}MB."
        super().__init__(self.message)

class CorruptedFileError(Exception):
    def __init__(self, filename: str, message: str = None):
        self.filename = filename
        self.message = message or f"Could not extract text from file {filename}. It may be empty or corrupted."
        super().__init__(self.message)

class GeminiUnavailableError(Exception):
    def __init__(self, message: str = "AI analysis skipped. Gemini API is currently unavailable."):
        self.message = message
        super().__init__(self.message)

class CandidateNotFoundError(Exception):
    def __init__(self, candidate_id: int):
        self.candidate_id = candidate_id
        self.message = f"Candidate with ID {candidate_id} not found."
        super().__init__(self.message)
