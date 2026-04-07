import os
import logging
import requests  # For Keycloak UUID fetch (if needed)
from redis.cluster import RedisCluster  # From redis-py

# Setup logging (similar to your Java Logger)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants (adapt from your PropertyConfigReader or env vars)
REDIS_CLUSTER_NODES = os.environ.get('REDIS_CLUSTER_NODES', '127.0.0.1').split(',')  # e.g., 'ip1,ip2,ip3'
REDIS_PORT = int(os.environ.get('REDIS_CLUSTER_NODES_PORT', 6379))
REDIS_PASSWORD = os.environ.get('REDIS_NODE_PASSWORD', None)  # None if no password
TID_T0002 = 't0002'  # From your constants
KEYCLOAK_SERVER_URL = os.environ.get('KEYCLOAK_SERVER_URL', 'https\://keycloak.dev-mytaxi.com')
KEYCLOAK_REALM = os.environ.get('KEYCLOAK_REALM', 'your-realm')
KEYCLOAK_CLIENT_ID = os.environ.get('KEYCLOAK_CLIENT_ID', 'your-client-id')
KEYCLOAK_CLIENT_SECRET = os.environ.get('KEYCLOAK_CLIENT_SECRET', 'your-client-secret')
KEYCLOAK_GRANT_TYPE = os.environ.get('KEYCLOAK_GRANT_TYPE', 'client_credentials')

# Helper to create Redis key (inferred from your Java createKey)
def create_key(user_type: str, user_id: str, user_uuid: str, tenant: str = None) -> str:
    """
    Constructs Redis key like 'otp:{user_type}:{user_id}:{user_uuid}:{tenant}' (if tenant provided).
    Adjust format if needed based on your exact createKey logic.
    """
    base_key = f"otp:{user_type.lower()}:{user_id}:{user_uuid}"
    if tenant:
        base_key += f":{tenant}"
    return base_key

# Optional: Fetch user UUID from Keycloak (equivalent to your getUserUuidFromKeycloak)
def get_user_uuid_from_keycloak(username: str, tenant_override: str = None) -> str:
    try:
        # Get access token first
        auth_url = f"{KEYCLOAK_SERVER_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token"
        auth_data = {
            'client_id': KEYCLOAK_CLIENT_ID,
            'client_secret': KEYCLOAK_CLIENT_SECRET,
            'grant_type': KEYCLOAK_GRANT_TYPE
        }
        response = requests.post(auth_url, data=auth_data)
        response.raise_for_status()
        access_token = response.json().get('access_token')

        # Search for user
        search_url = f"{KEYCLOAK_SERVER_URL}/admin/realms/{KEYCLOAK_REALM}/users?search={username}"
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        users = response.json()

        if not users:
            logger.warning(f"User not found: {username}")
            return None

        user_uuid = users[0].get('id')
        logger.info(f"User UUID for {username}: {user_uuid}")
        return user_uuid
    except Exception as e:
        logger.error(f"Failed to fetch UUID from Keycloak: {e}")
        return None

# Main function to get OTP from Redis (equivalent to your getOtpFromRedis)
def get_otp_from_redis(user_type: str, user_id: str, user_uuid: str, use_password: bool = True) -> tuple:
    """
    Fetches OTP from Redis cluster.
    Returns (otp, cross_tenant_otp) or (None, None) on failure.
    """
    if not user_uuid:
        logger.warning("Cannot get OTP: UUID is null or empty")
        return None, None

    # Create keys
    key = create_key(user_type, user_id, user_uuid)
    cross_tenant_key = create_key(user_type, user_id, user_uuid, TID_T0002)

    try:
        logger.info(f"Connecting to Redis cluster with {len(REDIS_CLUSTER_NODES)} nodes...")
        
        # Build startup nodes (list of dicts with host/port)
        startup_nodes = [{"host": node.strip(), "port": REDIS_PORT} for node in REDIS_CLUSTER_NODES]
        
        # Connect to Redis cluster
        rc = RedisCluster(
            startup_nodes=startup_nodes,
            decode_responses=True,  # Decode as strings
            password=REDIS_PASSWORD if use_password else None,
            socket_timeout=5.0,  # Add timeout for reliability
            socket_connect_timeout=5.0
        )
        
        # Fetch OTPs
        otp = rc.hget(key, "otp")
        cross_tenant_otp = rc.hget(cross_tenant_key, "otp")

        logger.info(f"OTP for User ({key}): {otp}")
        logger.info(f"Cross Tenant OTP for User ({cross_tenant_key}): {cross_tenant_otp}")

        # Optional: Save to some data store (adapt to your framework)
        # e.g., TestUtil.saveToSuiteDataStore(user_type.lower() + "OTP", otp)

        return otp, cross_tenant_otp

    except Exception as e:
        logger.error(f"Failed to get OTP from Redis: {e}")
        return None, None
    finally:
        if 'rc' in locals():
            rc.close()
            logger.info("Redis connection closed")

# Example Usage (integrate into your Appium script)
if __name__ == "__main__":
    # Example params (replace with your actual values)
    user_type = "dx"  # 'dx' for driver, 'px' for passenger
    user_id = "your_user_id"  # e.g., driver ID
    username = "your_username_for_keycloak"  # If UUID not known

    # Fetch UUID if needed
    user_uuid = get_user_uuid_from_keycloak(username)  # Or pass directly if known

    if user_uuid:
        otp, cross_tenant_otp = get_otp_from_redis(user_type, user_id, user_uuid, use_password=True)
        if otp:
            print(f"Retrieved OTP: {otp}")
            print(f"Retrieved Cross-Tenant OTP: {cross_tenant_otp}")
            # Now use this OTP in your Appium script (e.g., send_keys to OTP field)
        else:
            print("Failed to retrieve OTP")
    else:
        print("Failed to get user UUID")