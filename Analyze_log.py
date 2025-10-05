import os
import argparse
import logging
import smtplib
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv 

load_dotenv()  # Load environment variables from .env file

#setup logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Critical keywords to monitor
CRITICAL_KEYWORDS = ["ERROR", "FATAL", "CRITICAL"]

# ----------- FUNCTIONS -----------------

def is_valid_email(email):
    # Basic regex for email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def send_email_alerts(log_file_path,alerts,email_config):
    sender_email = email_config.get("sender")
    recipient_email = email_config.get("recipient")
    smtp_server = email_config.get("server")
    smtp_port = email_config.get("port")
    smtp_user = email_config.get("user")
    smtp_pass = email_config.get("pass")

    subject = "Log File Critical Alerts"
    body = f""" 
    Hi,
    The following critical issues were found in the log file {log_file_path}:\n

    {','.join(alerts)}

    Regards,
    Devops Team
    """

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(smtp_server,smtp_port) as server:
            server.starttls()
            server.login(smtp_user,smtp_pass)
            server.sendmail(sender_email,recipient_email,msg.as_string())
            logging.info(f"Email alert sent to {recipient_email}.")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")



def analyze_log(log_file_path,email_confg=None):
    """
    Analyze the log file for critical errors and send email alerts if any are found.

    """

    try:
        with open(log_file_path,"r")as f:
            log_content = f.readlines()
    except FileNotFoundError:
        logging.error(f"Log file {log_file_path} not found.")
        return
    
    alerts=[]

    for line_no,line in enumerate(log_content,start=1):
        for keyword in CRITICAL_KEYWORDS:
            if keyword in line:
                message = (f"[{keyword}] found at Line {line_no}: {line.strip()}")
                alerts.append(message)
                logging.warning(message)
    
    #send email alerts if any issues found

    if alerts and email_confg:
        send_email_alerts(log_file_path,alerts,email_confg)
    elif not alerts:
        logging.info("No critical issues found in the log file.")


        
# -------- MAIN -----------------

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Analyze log files for critical errors and send email alerts.")

    parser.add_argument("log_file", help="Path to the log file to analyze.")
    parser.add_argument("email_receipent", help="Email address to send alerts to.")

    args = parser.parse_args()

    log_file_path = args.log_file
    email_receipent = args.email_receipent

    if not log_file_path or not email_receipent:
        logging.error("Log file path and email recipient must be provided.")
        exit(1)
    elif not is_valid_email(email_receipent):
        logging.error("Invalid email address provided.")
        exit(1)

    email_config = {
            "server": os.getenv("SMTP_SERVER"),
            "port": os.getenv("PORT"),
            "user": os.getenv("SENDER_EMAIL_ADDRESS"),
            "pass": os.getenv("SENDER_EMAIL_PASSWORD"),
            "sender": os.getenv("SENDER_EMAIL_ADDRESS"),
            "recipient": email_receipent
        }
    
    analyze_log(log_file_path,email_config)