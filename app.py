from flask import Flask, request, jsonify, render_template, send_file
import sqlite3, requests,csv


app = Flask(__name__)

BOT_TOKEN = "8340443383:AAFLXTtG26gGUeleYb0k3h3uxrnP0SH2tiw"
CHAT_ID = "1275016992"
MAX_ALLOWED = 1

def db():
    return

sqlite3.connect("snacks.db", check_same_thread=False)

def telegram(msg):
    url = f""
    requests.post(url, json={"chat_id":CHAT_ID, "text":msg})


@app.route("/")
def scan_page():
    return render_template("scan.html")

@app.route("/scan")
def scan():
    qr = requests.json["qr"]

    token = request.json["token"]

    con = db()
    cur = con.cursor()

    cur.execute("SELECT used FROM tokens WHERE token_code=?", (token,))
    t = cur.fetchone()
    if not t:
        return jsonify({"status":"INVALID TOKEN"})

    if t[0]:
        return jsonify({"status":"TOKEN ALREADY USED"})
    
    cur.execute("INSERT INTO LOGS(qr_code, token_code) VALUES (?,?)", (qr, token))

    cur.execute("UPDATE tokens SET used=1 WHERE token_code=?")

    cur.execute("SELECT COUNT(*) FROM logs WHERE qr_code=?",(qr,))
    count = cur.fetchone()[0]

    if count > MAX_ALLOWED:
        cur.execute("UPDATE users SET flagged=1 WHERE qr_code=?", (qr,))
        telegram(f"Double Take Alert \nQR: {qr}\nCount: {count}")
        con.commit()
        return jsonify({"status":"FLAGGED"})
    
    con.commit()
    return jsonify({"status":"SUCCESS"})

app.route("/dashboard") 
def dashboard():
    cur = db().cursor()
    rows = cur.execute("SELECT * FROM logs").fetchall()

    with open("logs.csv","w",newline="") as f:
        writer = csv.writer(f)

        writer.writerow(["ID", "QR", "TOKEN","TIME"])

        writer.writerows(rows)

    return send_file("logs.csv", as_attachment=True)

# app.run()   

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)