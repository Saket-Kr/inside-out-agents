import uvicorn

from backend.app import create_app
from backend.core.config import HOST, PORT

app = create_app()

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host=HOST, port=int(PORT), reload=True)
