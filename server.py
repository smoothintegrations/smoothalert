from flask import Flask, request, jsonify
import smtplib
from email.mime.text import MIMEText
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "SmoothAlert server running"

@app.route("/sms", methods=["POST"])
def send_sms():
    data = request.get_json()
    phone = data.get("phone")
    carrier = data.get("carrier")
    message = data.get("message")

    gateways = {
        "verizon": "vtext.com",
        "att": "txt.att.net",
        "tmobile": "tmomail.net",
        "sprint": "messaging.sprintpcs.com"
    }

    if not phone or not carrier or not message:
        return jsonify({"error": "Missing fields"}), 400

    if carrier.lower() not in gateways:
        return jsonify({"error": "Unknown carrier"}), 400

    to = f"{phone}@{gateways[carrier.lower()]}"
    msg = MIMEText(message)
    msg["From"] = os.environ["GMAIL_USER"]
    msg["To"] = to
    msg["Subject"] = "🚨 SmoothAlert"

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(os.environ["GMAIL_USER"], os.environ["GMAIL_PASS"])
        server.sendmail(os.environ["GMAIL_USER"], to, msg.as_string())
        server.quit()
        return jsonify({"status": "sent", "to": to})
    except Exception as e:
        print(e)
        return jsonify({"error": "failed to send sms"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)




