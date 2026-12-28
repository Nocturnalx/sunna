import os
import uvicorn
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("RELOAD", "false").lower() == "true"

    print(f"Starting server on {host}:{port} (reload={reload})")

    uvicorn.run("sunna.main:app", host=host, port=port, reload=reload)

if __name__ == "__main__":
    main()