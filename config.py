import os
from dotenv import load_dotenv

load_dotenv()


TOKEN = os.getenv('TOKEN')
SUPER_ADMIN = int(os.getenv('SUPER_ADMIN'))