"""IBM Cloud IAM Token Exchange and Token Caching."""

import os
import time
import logging
from typing import Optional, Dict
from pathlib import Path
import requests

logger = logging.getLogger("IAMAuth")

IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"

_CACHED_TOKEN: Optional[str] = None
_TOKEN_EXPIRY: float = 0.0


def load_credentials_from_file(filepath: str = "ibm-credentials.env") -> Dict[str, str]:
    """Safely parse ibm-credentials.env without printing secrets."""
    creds = {}
    path = Path(filepath)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        creds[k.strip()] = v.strip()
        except Exception as e:
            logger.warning(f"Could not read {filepath}: {e}")
    return creds


def get_iam_bearer_token() -> Optional[str]:
    """
    Exchange IBM Cloud API key for an IAM Bearer access token.
    Caches token in memory and automatically refreshes prior to expiration.
    """
    global _CACHED_TOKEN, _TOKEN_EXPIRY

    now = time.time()
    if _CACHED_TOKEN and now < (_TOKEN_EXPIRY - 300):
        return _CACHED_TOKEN

    # Locate API key
    creds = load_credentials_from_file()
    api_key = (
        os.getenv("ORCHESTRATE_IAM_APIKEY") or
        os.getenv("ORCHESTRATE_APIKEY") or
        os.getenv("WATSONX_APIKEY") or
        creds.get("ORCHESTRATE_IAM_APIKEY") or
        creds.get("ORCHESTRATE_APIKEY")
    )

    if not api_key:
        logger.warning("No IBM Cloud API key discovered in env or credentials file.")
        return None

    try:
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key
        }
        resp = requests.post(IAM_TOKEN_URL, headers=headers, data=data, timeout=12)
        if resp.status_code == 200:
            token_data = resp.json()
            access_token = token_data.get("access_token")
            expires_in = token_data.get("expires_in", 3600)

            _CACHED_TOKEN = access_token
            _TOKEN_EXPIRY = now + expires_in
            logger.info(f"Successfully obtained IBM IAM access token (valid for {expires_in}s).")
            return _CACHED_TOKEN
        else:
            logger.error(f"IAM token exchange failed with status {resp.status_code}: {resp.text[:120]}")
            return None
    except Exception as e:
        logger.error(f"IAM token request error: {e}")
        return None
