import os

from imagekitio import ImageKit
from dotenv import load_dotenv


load_dotenv()

IMAGEKIT_PRIVATE_KEY = os.getenv("IMAGEKIT_PRIVATE_KEY")
IMAGEKIT_URL = os.getenv("IMAGEKIT_URL")


imagekit = ImageKit(
    private_key=IMAGEKIT_PRIVATE_KEY,
)
