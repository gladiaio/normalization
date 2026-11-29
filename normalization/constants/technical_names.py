"""Endings that make a word followed by a dot and a word a technical name.

Read by convert_dots_to_words_in_technical_contexts_keeping_dates_and_sentences:
"example.com" and "report.pdf" are a domain and a file name, "home.then" is a
sentence end written without its space. A two-letter ending is a country domain
("example.de") and needs no entry.
"""

TOP_LEVEL_DOMAINS: frozenset[str] = frozenset(
    {
        "app", "art", "biz", "blog", "cloud", "com", "dev", "edu", "gov", "info",
        "int", "mil", "net", "online", "org", "pro", "shop", "site", "store",
        "tech", "xyz",
    }
)  # fmt: skip

FILE_EXTENSIONS: frozenset[str] = frozenset(
    {
        "aac", "apk", "avi", "bat", "bin", "bmp", "cfg", "conf", "cpp", "css",
        "csv", "dmg", "doc", "docx", "epub", "exe", "flac", "gif", "gz", "heic",
        "htm", "html", "ini", "iso", "java", "jpeg", "jpg", "json", "log", "m4a",
        "md", "mkv", "mov", "mp3", "mp4", "odt", "ogg", "pdf", "php", "png",
        "ppt", "pptx", "py", "rar", "rtf", "sh", "sql", "svg", "tar", "tiff",
        "toml", "tsv", "txt", "wav", "webm", "webp", "xls", "xlsx", "xml",
        "yaml", "yml", "zip",
    }
)  # fmt: skip
