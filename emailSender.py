import requests
from typing import List, Dict, Any, Optional, Union
import pandas as pd
import logging
from auth import MicrosoftGraphAuth
from templates import EmailTemplateManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class MicrosoftGraphEmailSender:
    """
    A complete implementation for sending emails via Microsoft Graph API
    Supports both text and table data with To, CC, BCC recipients
    """
    
    def __init__(self, client_id: str, tenant_id: str, client_secret: str):
        """
        Initialize the Graph email sender
        
        Args:
            client_id: Azure AD application client ID
            tenant_id: Azure AD tenant ID
            client_secret: Azure AD application client secret
        """
        self.auth = MicrosoftGraphAuth(client_id, tenant_id, client_secret)
        self.template_manager = EmailTemplateManager()
    
    @property
    def access_token(self):
        """Get the current access token"""
        return self.auth.access_token
    
    @property
    def graph_endpoint(self):
        """Get the Graph API endpoint"""
        return self.auth.graph_endpoint
    
    def get_access_token(self) -> str:
        """Get access token via auth module"""
        return self.auth.get_access_token()
    
    def test_permissions(self, sender_email: str) -> bool:
        """Test permissions via auth module"""
        return self.auth.test_permissions(sender_email)
    
    def send_email(self,
                   sender_email: str,
                   to_recipients: List[str],
                   subject: str,
                   content: str = "",
                   table_data: Optional[Union[List[Dict], pd.DataFrame]] = None,
                   table_title: str = "",
                   cc_recipients: Optional[List[str]] = None,
                   bcc_recipients: Optional[List[str]] = None,
                   template_header: str = "",
                   template_footer: str = "",
                   importance: str = "normal") -> bool:
        """
        Send email using Microsoft Graph API
        
        Args:
            sender_email: Email address of the sender
            to_recipients: List of recipient email addresses
            subject: Email subject
            content: Text content
            table_data: Optional table data
            table_title: Title for the table
            cc_recipients: List of CC recipients
            bcc_recipients: List of BCC recipients
            template_header: Optional header for the email template
            template_footer: Optional footer for the email template
            importance: Email importance (low, normal, high)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Ensure we have an access token
            if not self.access_token:
                self.get_access_token()
            
            # Test permissions first
            if not self.test_permissions(sender_email):
                logger.error("Permission test failed. Cannot proceed with sending email.")
                return False
            
            # Create email body using the template
            html_body = self.template_manager.create_email_template(
                subject=subject,
                content=content,
                table_data=table_data,
                table_title=table_title,
                template_header=template_header,
                template_footer=template_footer
            )
            
            # Prepare recipients
            to_list = [{"emailAddress": {"address": email}} for email in to_recipients]
            cc_list = [{"emailAddress": {"address": email}} for email in (cc_recipients or [])]
            bcc_list = [{"emailAddress": {"address": email}} for email in (bcc_recipients or [])]
            
            # Prepare the email message
            email_message = {
                "message": {
                    "subject": subject,
                    "body": {
                        "contentType": "HTML",
                        "content": html_body
                    },
                    "toRecipients": to_list,
                    "importance": importance
                }
            }
            
            # Add CC recipients if provided
            if cc_list:
                email_message["message"]["ccRecipients"] = cc_list
            
            # Add BCC recipients if provided
            if bcc_list:
                email_message["message"]["bccRecipients"] = bcc_list
            
            # Prepare headers
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            # Send the email
            send_url = f"{self.graph_endpoint}/users/{sender_email}/sendMail"
            logger.info(f"Sending email to: {send_url}")
            
            response = requests.post(send_url, json=email_message, headers=headers)
            
            if response.status_code == 202:
                logger.info(f"Email sent successfully to {', '.join(to_recipients)}")
                return True
            else:
                logger.error(f"Failed to send email. Status code: {response.status_code}")
                logger.error(f"Response headers: {dict(response.headers)}")
                logger.error(f"Response body: {response.text}")
                
                # Provide specific error guidance
                if response.status_code == 401:
                    logger.error("401 Unauthorized - Check your app registration permissions:")
                    logger.error("- Mail.Send (Application permission)")
                    logger.error("- Mail.ReadWrite (Application permission)")  
                    logger.error("- User.Read.All (Application permission)")
                elif response.status_code == 403:
                    logger.error("403 Forbidden - Admin consent may be required for your app")
                elif response.status_code == 404:
                    logger.error(f"404 Not Found - Check if sender email {sender_email} exists")
                
                return False
                
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False