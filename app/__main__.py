import uvicorn

from . import config
from .server import create_app

if __name__ == "__main__":
    uvicorn.run(create_app(), host="0.0.0.0", port=config.PORT, proxy_headers=True, forwarded_allow_ips="*")
