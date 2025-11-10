import os, smtplib, psycopg2, pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# --- Postgres env ---
PG_HOST = os.getenv("PG_HOST")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_DB   = os.getenv("PG_DB")
PG_USER = os.getenv("PG_USER")
PG_PASS = os.getenv("PG_PASS")

# --- Email env ---
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
MAIL_FROM = os.getenv("MAIL_FROM")
MAIL_TO   = os.getenv("MAIL_TO")
MAIL_SUBJ = os.getenv("MAIL_SUBJ", "Weekly Postgres Analysis")
# MailHog does NOT support STARTTLS; make it optional
SMTP_STARTTLS = os.getenv("SMTP_STARTTLS", "true").lower() in ("1", "true", "yes")

# --- SQL (safe default) ---
QUERY = os.getenv("QUERY", "select now() as run_time, 0 as example;")

def run_query():
    conn = psycopg2.connect(
        host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER, password=PG_PASS
    )
    try:
        df = pd.read_sql_query(QUERY, conn)
        return df
    finally:
        conn.close()

def df_to_html(df: pd.DataFrame) -> str:
    return df.to_html(index=False, border=0)

def send_email(html_content: str):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = MAIL_SUBJ
    msg["From"]    = MAIL_FROM
    msg["To"]      = MAIL_TO
    msg.attach(MIMEText(html_content, "html"))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
        if SMTP_STARTTLS:
            s.starttls()
        if SMTP_USER:
            s.login(SMTP_USER, SMTP_PASS)
        s.sendmail(MAIL_FROM, [MAIL_TO], msg.as_string())

if __name__ == "__main__":
    df = run_query()
    html = f"<h3>Weekly Analysis</h3>{df_to_html(df)}"
    send_email(html)
    print("Report sent.")
