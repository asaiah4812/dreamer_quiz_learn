import os
import requests
import logging
from io import BytesIO
from django.conf import settings
from cloudinary_storage.storage import RawMediaCloudinaryStorage
import cloudinary.utils

logger = logging.getLogger(__name__)

class SmartCloudinaryStorage(RawMediaCloudinaryStorage):
    """
    Custom Cloudinary storage backend for educational study documents (.pdf, .docx, .doc).
    1. Uploads files with resource_type='raw' so Cloudinary accepts PDFs and Word .docx (ZIP archive) files without 'Unsupported ZIP' errors.
    2. Overrides _open() to fetch raw files using Cloudinary API credentials or signed URLs, preventing 401 Unauthorized errors.
    """
    def _open(self, name, mode='rb'):
        try:
            return super()._open(name, mode)
        except requests.exceptions.HTTPError as e:
            logger.warning(f"Standard Cloudinary raw GET for {name} returned error: {e}. Retrying with API authentication...")
            
            api_key = getattr(settings, 'CLOUDINARY_STORAGE', {}).get('API_KEY') or os.getenv('CLOUDINARY_API_KEY')
            api_secret = getattr(settings, 'CLOUDINARY_STORAGE', {}).get('API_SECRET') or os.getenv('CLOUDINARY_API_SECRET')

            url = self.url(name)
            
            # Attempt 1: Fetch with Basic Auth using Cloudinary API Credentials
            if api_key and api_secret:
                res = requests.get(url, auth=(api_key, api_secret))
                if res.status_code == 200:
                    return BytesIO(res.content)

            # Attempt 2: Fetch via Cloudinary Signed URL
            try:
                signed_url, _ = cloudinary.utils.cloudinary_url(
                    name,
                    resource_type='raw',
                    type='upload',
                    sign_url=True
                )
                res2 = requests.get(signed_url, auth=(api_key, api_secret) if api_key and api_secret else None)
                if res2.status_code == 200:
                    return BytesIO(res2.content)
            except Exception as sign_err:
                logger.warning(f"Signed URL generation failed: {sign_err}")

            raise e
