import os
import uvicorn
from dotenv import load_dotenv

def main():
    load_dotenv()

    environment = os.getenv("ENVIRONMENT", "development")
    is_debug = environment == "development"

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("RELOAD", "false").lower() == "true"

    print(f"Starting server on {host}:{port} (reload={reload})")

    uvicorn.run(
            "sunna.main:app",
            host=host,
            port=port,
            reload=is_debug,
            access_log=is_debug,
            log_level="info"
        )

if __name__ == "__main__":
    main()