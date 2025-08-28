import pandas as pd
import os
from emailSender import MicrosoftGraphEmailSender
from templates import EmailTemplateExamples


class EmailExampleRunner:
    """Example usage patterns for the email sender"""
    
    def __init__(self, email_sender: MicrosoftGraphEmailSender):
        self.email_sender = email_sender
    
    def send_text_email_example(self):
        """Example: Send a text-only email"""
        return self.email_sender.send_email(
            sender_email="deysupratim72@gmail.com",
            to_recipients=["raktimbar7@gmail.com"],
            subject="Weekly Update - Text Only",
            content="Hello,\n\nThis is our weekly update.\n\nBest regards,\nYour Team",
            template_header="Weekly Team Update",
            template_footer="This is an automated message from our system."
        )
    
    def send_table_email_example(self):
        """Example: Send an email with table data"""
        sample_data = EmailTemplateExamples.create_sample_table_data()
        
        return self.email_sender.send_email(
            sender_email="deysupratim72@gmail.com",
            to_recipients=["raktimbar7@gmail.com"],
            cc_recipients=[],
            subject="Monthly Sales Report",
            content="Please find the monthly sales report below:",
            table_data=sample_data,
            table_title="Sales Performance Summary",
            template_header="Monthly Sales Report - November 2024",
            template_footer="For questions, contact sales@company.com"
        )
    
    def send_mixed_content_example(self):
        """Example: Send an email with both text and table"""
        sample_data = EmailTemplateExamples.create_sample_table_data()
        
        return self.email_sender.send_email(
            sender_email="deysupratim72@gmail.com",
            to_recipients=["raktimbar7@gmail.com"],
            cc_recipients=[],
            bcc_recipients=[],
            subject="Quarterly Review - Mixed Content",
            content="Dear Team,\n\nI hope this email finds you well. Please review the quarterly performance data below.\n\nKey highlights:\n• Overall performance exceeded expectations\n• New team members are performing well\n• We need to focus on the pending items\n\nPlease let me know if you have any questions.",
            table_data=sample_data,
            table_title="Q4 Performance Metrics",
            template_header="Quarterly Performance Review",
            template_footer="Confidential - For internal use only",
            importance="high"
        )


def main():
    """
    Main function demonstrating how to use the email sender
    Replace these credentials with your actual Azure AD app registration details
    """
    
    # Your Azure AD app registration details from environment variables
    CLIENT_ID = os.getenv("CLIENT_ID", "3cd221e4-d0ef-4678-a0fe-10994e1d4a9c")
    TENANT_ID = os.getenv("TENANT_ID", "eaf1bf5a-0d49-4c48-9685-5cdbf6c5c5cc")
    CLIENT_SECRET = os.getenv("CLIENT_SECRET", "TlJ8Q~Maxwnm3tJJ937-pfLcdQon3H2-qg5Voa7i")
    
    try:
        # Initialize the email sender
        email_sender = MicrosoftGraphEmailSender(
            client_id=CLIENT_ID,
            tenant_id=TENANT_ID,
            client_secret=CLIENT_SECRET
        )
        
        # Initialize example runner
        example_runner = EmailExampleRunner(email_sender)
        
        # Test permissions first
        print("Testing permissions...")
        if not email_sender.test_permissions("deysupratim72@gmail.com"):
            print("❌ Permission test failed. Please check your Azure AD app configuration.")
            print("\nRequired steps:")
            print("1. Go to Azure Portal > App registrations > Your app")
            print("2. Go to API permissions")
            print("3. Add these Application permissions:")
            print("   - Microsoft Graph > Mail.Send")
            print("   - Microsoft Graph > Mail.ReadWrite") 
            print("   - Microsoft Graph > User.Read.All")
            print("4. Click 'Grant admin consent'")
            return
        
        print("✅ Permissions test passed!")
        
        # Example 1: Send text-only email
        print("\nSending text-only email...")
        success = example_runner.send_text_email_example()
        print(f"Text email sent: {success}")
        
        if success:
            # Example 2: Send email with table data
            print("\nSending email with table data...")
            success = example_runner.send_table_email_example()
            print(f"Table email sent: {success}")
            
            # Example 3: Send email with mixed content
            print("\nSending email with mixed content...")
            success = example_runner.send_mixed_content_example()
            print(f"Mixed content email sent: {success}")
            
            # Custom example with DataFrame
            print("\nSending email with DataFrame...")
            df_data = pd.DataFrame({
                'Product': ['Widget A', 'Widget B', 'Widget C'],
                'Sales': [1000, 1500, 800],
                'Profit': ['$10K', '$18K', '$12K']
            })
            
            success = email_sender.send_email(
                sender_email="deysupratim72@gmail.com",
                to_recipients=["raktimbar7@gmail.com"],
                subject="Product Sales Data",
                content="Here's the latest product sales data:",
                table_data=df_data,
                table_title="Product Performance",
                importance="normal"
            )
            print(f"DataFrame email sent: {success}")
        
    except Exception as e:
        print(f"Error in main execution: {e}")


if __name__ == "__main__":
    main()