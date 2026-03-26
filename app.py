from flask import Flask, render_template, request, session, redirect
import random
import smtplib
import sqlite3
import time
import os

app = Flask(__name__)
app.secret_key = "secret123"

OTP_EXPIRY = 120


def send_otp(email, otp):

    sender = "girishkawale04@gmail.com"
    password = "enfr axge xrfs gdpg"

    message = f"Subject: OTP Verification\n\nYour OTP is {otp}"

    server = smtplib.SMTP("smtp.gmail.com",587)
    server.starttls()
    server.login(sender,password)
    server.sendmail(sender,email,message)
    server.quit()


@app.route("/")
def login():
    return render_template("login.html")


@app.route("/send_otp", methods=["POST"])
def send():

    email = request.form["email"]

    otp = random.randint(100000,999999)

    session["otp"] = str(otp)
    session["email"] = email
    session["otp_time"] = time.time()

    send_otp(email,otp)

    return render_template("verify.html")


@app.route("/verify", methods=["POST"])
def verify():

    user_otp = request.form["otp"]

    if time.time() - session["otp_time"] > OTP_EXPIRY:
        return "OTP Expired"

    if user_otp == session["otp"]:

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("INSERT INTO users(email) VALUES(?)",(session["email"],))

        conn.commit()
        conn.close()

        return render_template("success.html")

    else:
        return "Invalid OTP"


@app.route("/resend")
def resend():

    email = session["email"]

    otp = random.randint(100000,999999)

    session["otp"] = str(otp)
    session["otp_time"] = time.time()

    send_otp(email,otp)

    return render_template("verify.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)