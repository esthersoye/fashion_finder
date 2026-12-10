import os

class Config:
    #set SECRET_KEY as an environment variable in production
    SECRET_KEY = os.environ.get("SECRET_KEY") or "fashion-finder-secret-key"
