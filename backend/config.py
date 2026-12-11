from os import getenv


CORS_ORIGINS = [
    origin.strip()
    for origin in getenv(
        "CHATBOT_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]