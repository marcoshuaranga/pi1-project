import unicodedata


def normalize_ticket_title(title: str | None) -> str:
    """Lowercase, remove Unicode combining marks, and collapse whitespace."""
    decomposed = unicodedata.normalize("NFD", (title or "").lower())
    without_marks = "".join(
        character for character in decomposed if unicodedata.category(character) != "Mn"
    )
    return " ".join(without_marks.split())
