import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class MicrosoftGraphAuth:
    """
    Handles Microsoft Graph API authentication using client credentials flow
    """
    
    def __init__(self, client_id: str, tenant_id: str, client_secret: str):
        """
        Initialize the Graph authentication
        
        Args:
            client_id: Azure AD application client ID
            tenant_id: Azure AD tenant ID
            client_secret: Azure AD application client secret
        """
        self.client_id = client_id
        self.tenant_id = tenant_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_endpoint = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
        self.graph_endpoint = "https://graph.microsoft.com/v1.0"
    
    def get_access_token(self) -> str:
        """
        Get access token using client credentials flow
        
        Returns:
            Access token string
        """
        try:
            # Prepare the token request
            token_data = {
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'scope': 'https://graph.microsoft.com/.default'
            }
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            # Make the token request
            response = requests.post(self.token_endpoint, data=token_data, headers=headers)
            
            if response.status_code != 200:
                logger.error(f"Token request failed with status {response.status_code}")
                logger.error(f"Token response: {response.text}")
                raise Exception(f"Failed to get access token: HTTP {response.status_code}")
            
            token_info = response.json()
            if 'access_token' not in token_info:
                logger.error(f"No access token in response: {token_info}")
                raise Exception("No access token received")
            
            self.access_token = token_info['access_token']
            logger.info("Access token obtained successfully")
            
            # Log token info (without exposing the actual token)
            logger.info(f"Token type: {token_info.get('token_type', 'N/A')}")
            logger.info(f"Expires in: {token_info.get('expires_in', 'N/A')} seconds")
            
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error getting access token: {e}")
            raise Exception(f"Failed to get access token: {e}")
        except Exception as e:
            logger.error(f"Error getting access token: {e}")
            raise
    
    def test_permissions(self, sender_email: str) -> bool:
        """
        Test if the current token has the required permissions
        
        Args:
            sender_email: Email address to test permissions for
            
        Returns:
            True if permissions are adequate, False otherwise
        """
        try:
            if not self.access_token:
                self.get_access_token()
            
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            # Test if we can access the user
            test_url = f"{self.graph_endpoint}/users/{sender_email}"
            response = requests.get(test_url, headers=headers)
            
            logger.info(f"Permission test - Status: {response.status_code}")
            
            if response.status_code == 200:
                user_info = response.json()
                logger.info(f"Successfully accessed user: {user_info.get('displayName', 'N/A')}")
                return True
            elif response.status_code == 401:
                logger.error("401 Unauthorized - Check your app permissions")
                logger.error("Required permissions: Mail.Send, Mail.ReadWrite, User.Read.All")
                return False
            elif response.status_code == 403:
                logger.error("403 Forbidden - App has permissions but user consent may be missing")
                return False
            elif response.status_code == 404:
                logger.error(f"404 Not Found - User {sender_email} not found")
                return False
            else:
                logger.error(f"Unexpected status code: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error testing permissions: {e}")
            return False