from lingua import (
    Language,
    LanguageDetectorBuilder
)

languages = [
    Language.ENGLISH,
    Language.HINDI,
    Language.FRENCH,
    Language.SPANISH,
    Language.GERMAN,
    Language.KOREAN,
    Language.JAPANESE
]

detector = (
    LanguageDetectorBuilder
    .from_languages(*languages)
    .build()
)

LANGUAGE_CODES = {
    Language.ENGLISH: "en",
    Language.HINDI: "hi",
    Language.FRENCH: "fr",
    Language.SPANISH: "es",
    Language.GERMAN: "de",
    Language.KOREAN:"ko",
    Language.JAPANESE:"ja"
}


def detect_language(text: str) -> str:
    language = detector.detect_language_of(text)

    if language is None:
        return "en"

    return LANGUAGE_CODES.get(language, "en")