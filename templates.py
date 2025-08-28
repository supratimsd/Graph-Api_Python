from typing import List, Dict, Optional, Union
import pandas as pd
from datetime import datetime


class EmailTemplateManager:
    """
    Handles email template creation and formatting
    """
    
    def format_table_as_html(self, data: Union[List[Dict], pd.DataFrame], table_title: str = "") -> str:
        """
        Convert table data to HTML format for email
        
        Args:
            data: List of dictionaries or pandas DataFrame
            table_title: Optional title for the table
            
        Returns:
            HTML formatted table string
        """
        if isinstance(data, pd.DataFrame):
            df = data
        elif isinstance(data, list) and len(data) > 0:
            df = pd.DataFrame(data)
        else:
            return "<p>No table data provided</p>"
        
        # Create HTML table with styling
        html_table = f"""
        <div style="margin: 20px 0;">
            {f'<h3 style="color: #0078d4; margin-bottom: 10px;">{table_title}</h3>' if table_title else ''}
            <table style="border-collapse: collapse; width: 100%; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;">
                <thead>
                    <tr style="background-color: #0078d4; color: white;">
        """
        
        # Add headers
        for column in df.columns:
            html_table += f'<th style="border: 1px solid #ddd; padding: 12px; text-align: left;">{column}</th>'
        
        html_table += "</tr></thead><tbody>"
        
        # Add rows with alternating colors
        for index, row in df.iterrows():
            bg_color = "#f9f9f9" if index % 2 == 0 else "white"
            html_table += f'<tr style="background-color: {bg_color};">'
            for value in row:
                html_table += f'<td style="border: 1px solid #ddd; padding: 12px;">{value}</td>'
            html_table += "</tr>"
        
        html_table += "</tbody></table></div>"
        return html_table
    
    def create_email_template(self, 
                            subject: str,
                            content: str = "",
                            table_data: Optional[Union[List[Dict], pd.DataFrame]] = None,
                            table_title: str = "",
                            template_header: str = "",
                            template_footer: str = "") -> str:
        """
        Create a generic email template that can handle both text and table data
        
        Args:
            subject: Email subject
            content: Text content
            table_data: Optional table data (list of dicts or DataFrame)
            table_title: Title for the table
            template_header: Optional header text
            template_footer: Optional footer text
            
        Returns:
            HTML formatted email body
        """
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background-color: #0078d4;
                    color: white;
                    padding: 20px;
                    border-radius: 5px 5px 0 0;
                }}
                .content {{
                    background-color: #f8f9fa;
                    padding: 20px;
                    border-left: 3px solid #0078d4;
                }}
                .footer {{
                    background-color: #e9ecef;
                    padding: 15px;
                    text-align: center;
                    font-size: 0.9em;
                    color: #6c757d;
                    border-radius: 0 0 5px 5px;
                }}
            </style>
        </head>
        <body>
        """
        
        # Add header if provided
        if template_header:
            html_body += f'<div class="header"><h2>{template_header}</h2></div>'
        
        html_body += '<div class="content">'
        
        # Add text content if provided
        if content:
            # Convert line breaks to HTML
            formatted_content = content.replace('\n', '<br>')
            html_body += f'<div style="margin-bottom: 20px;">{formatted_content}</div>'
        
        # Add table if provided
        if table_data is not None:
            html_body += self.format_table_as_html(table_data, table_title)
        
        html_body += '</div>'
        
        # Add footer if provided
        if template_footer:
            html_body += f'<div class="footer">{template_footer}</div>'
        else:
            html_body += f'<div class="footer">Sent via Microsoft Graph API • {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>'
        
        html_body += '</body></html>'
        
        return html_body


class EmailTemplateExamples:
    """Example templates and usage patterns"""
    
    @staticmethod
    def create_sample_table_data() -> List[Dict]:
        """Create sample table data for testing"""
        return [
            {"Name": "John Doe", "Department": "Sales", "Revenue": "$50,000", "Status": "Active"},
            {"Name": "Jane Smith", "Department": "Marketing", "Revenue": "$75,000", "Status": "Active"},
            {"Name": "Bob Johnson", "Department": "IT", "Revenue": "$60,000", "Status": "Pending"},
            {"Name": "Alice Brown", "Department": "HR", "Revenue": "$45,000", "Status": "Active"}
        ]