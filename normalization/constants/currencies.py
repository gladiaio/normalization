"""Currency symbols and ISO codes, mapped to the code whose words a language gives.

Read by gladia-4's convert_currency_symbols_to_words: a symbol or code next to an
amount is written as the language's word for its code (``LanguageConfig.currency_words``).
"""

# The cent sign is not an ISO code: its words are the words of a currency's hundredth
# ("cents", "centimes", "øre").
CENT = "CENT"

# Symbols written before or after an amount, in any language. A language adds its own
# (da "kr.", pl "zł") in ``LanguageConfig.currency_symbols``.
CURRENCY_SYMBOLS: dict[str, str] = {
    "€": "EUR",
    "$": "USD",
    "£": "GBP",
    "¥": "JPY",
    "¢": CENT,
    "₹": "INR",
    "₽": "RUB",
    "₩": "KRW",
    "₫": "VND",
    "₪": "ILS",
    "₺": "TRY",
    "₴": "UAH",
    "₱": "PHP",
    "₦": "NGN",
    "₣": "CHF",
    "₸": "KZT",
    "฿": "THB",
    "R$": "BRL",
    "US$": "USD",
    "A$": "AUD",
    "AU$": "AUD",
    "C$": "CAD",
    "CA$": "CAD",
    "NZ$": "NZD",
    "HK$": "HKD",
    "S$": "SGD",
    "Rs.": "INR",
    "Rs": "INR",
}

# ISO 4217 codes read as a currency when they stand next to an amount, written in
# capitals. Codes that are also common words in capitals are left out ("TRY", "ALL",
# "PEN", "MAD", "COP").
CURRENCY_CODES: frozenset[str] = frozenset(
    {
        "EUR",
        "USD",
        "GBP",
        "JPY",
        "CNY",
        "RMB",
        "CHF",
        "INR",
        "RUB",
        "KRW",
        "VND",
        "ILS",
        "NIS",
        "UAH",
        "BRL",
        "PLN",
        "CZK",
        "HUF",
        "RON",
        "DKK",
        "SEK",
        "NOK",
        "ISK",
        "AUD",
        "CAD",
        "NZD",
        "HKD",
        "SGD",
        "ZAR",
        "SAR",
        "AED",
    }
)

# The code whose words a language uses for a currency it has no words of its own for:
# an Australian or Canadian amount is said in dollars.
CURRENCY_WORDS_FALLBACK: dict[str, str] = {
    "AUD": "USD",
    "CAD": "USD",
    "NZD": "USD",
    "HKD": "USD",
    "SGD": "USD",
    "RMB": "CNY",
    "NIS": "ILS",
}
