from dotenv import load_dotenv
import os
load_dotenv()
print(os.getenv("BASE_URL"))