import unicodedata


def remove_null_characters(value: object) -> object:
    """PostgreSQL metin sütunları NUL karakterini kabul etmez. Metin olmayan değere dokunmaz."""
    return value.replace("\x00", "") if isinstance(value, str) else value


def fold_text(value: str) -> str:
    """Büyük/küçük harf farkını yok sayan karşılaştırma anahtarı. Yetenek adları her yerde bununla kıyaslanır.

    Türkçe İ/ı ile İngilizce I/i aynı sayılır (İletişim = iletişim, LINUX = linux). `casefold()` tek başına
    yetmez: "İ" harfini "i" ve birleşen noktaya (U+0307) çevirir.
    """
    return unicodedata.normalize("NFKC", value).casefold().replace("i\u0307", "i").replace("ı", "i")
