# # from flask import Flask, request, jsonify, render_template, send_file
# # import sqlite3, requests,csv


# # app = Flask(__name__)

# # BOT_TOKEN = "8340443383:AAFLXTtG26gGUeleYb0k3h3uxrnP0SH2tiw"
# # CHAT_ID = "1275016992"
# # MAX_ALLOWED = 1

# # def db():
# #     return

# # sqlite3.connect("snacks.db", check_same_thread=False)

# # def telegram(msg):
# #     url = f"t.me/Raas_Manjari_bot"
# #     requests.post(url, json={"chat_id":CHAT_ID, "text":msg})


# # @app.route("/")
# # def scan_page():
# #     return render_template("scan.html")

# # @app.route("/scan")
# # def scan():
# #     qr = requests.json["qr"]

# #     token = request.json["token"]

# #     con = db()
# #     cur = con.cursor()

# #     cur.execute("SELECT used FROM tokens WHERE token_code=?", (token,))
# #     t = cur.fetchone()
# #     if not t:
# #         return jsonify({"status":"INVALID TOKEN"})

# #     if t[0]:
# #         return jsonify({"status":"TOKEN ALREADY USED"})
    
# #     cur.execute("INSERT INTO LOGS(qr_code, token_code) VALUES (?,?)", (qr, token))

# #     cur.execute("UPDATE tokens SET used=1 WHERE token_code=?")

# #     cur.execute("SELECT COUNT(*) FROM logs WHERE qr_code=?",(qr,))
# #     count = cur.fetchone()[0]

# #     if count > MAX_ALLOWED:
# #         cur.execute("UPDATE users SET flagged=1 WHERE qr_code=?", (qr,))
# #         telegram(f"Double Take Alert \nQR: {qr}\nCount: {count}")
# #         con.commit()
# #         return jsonify({"status":"FLAGGED"})
    
# #     con.commit()
# #     return jsonify({"status":"SUCCESS"})

# # app.route("/dashboard") 
# # def dashboard():
# #     cur = db().cursor()
# #     rows = cur.execute("SELECT * FROM logs").fetchall()

# #     with open("logs.csv","w",newline="") as f:
# #         writer = csv.writer(f)

# #         writer.writerow(["ID", "QR", "TOKEN","TIME"])

# #         writer.writerows(rows)

# #     return send_file("logs.csv", as_attachment=True)

# # # app.run()   

# # if __name__=="__main__":
# #     app.run(host="0.0.0.0", port=10000)


# from flask import Flask, request, jsonify, render_template, send_file
# import sqlite3, csv, requests

# app = Flask(__name__)

# BOT_TOKEN = "8340443383:AAFLXTtG26gGUeleYb0k3h3uxrnP0SH2tiw"
# CHAT_ID = "1275016992"
# MAX_ALLOWED = 1

# def db():
#     return sqlite3.connect("snacks.db", check_same_thread=False)

# def telegram(msg):
#     try:
#         url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
#         requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=3)
#     except:
#         pass

# # Scanner page
# @app.route("/")
# def scan_page():
#     return render_template("scan.html")

# # Scan API
# @app.route("/scan", methods=["POST"])
# def scan():
#     data = request.json
#     qr = data.get("qr")
#     token = data.get("token")

#     if not qr or not token:
#         return jsonify({"status": "INVALID DATA"})

#     con = db()
#     cur = con.cursor()

#     cur.execute("SELECT used FROM tokens WHERE token_code=?", (token,))
#     t = cur.fetchone()
#     if not t:
#         return jsonify({"status": "INVALID TOKEN"})
#     if t[0] == 1:
#         return jsonify({"status": "TOKEN ALREADY USED"})

#     cur.execute("INSERT INTO logs (qr_code, token_code) VALUES (?,?)", (qr, token))
#     cur.execute("UPDATE tokens SET used=1 WHERE token_code=?", (token,))

#     cur.execute("SELECT COUNT(*) FROM logs WHERE qr_code=?", (qr,))
#     count = cur.fetchone()[0]

#     if count > MAX_ALLOWED:
#         cur.execute("UPDATE users SET flagged=1 WHERE qr_code=?", (qr,))
#         telegram(f"⚠ DOUBLE TAKE ALERT\nQR: {qr}\nCount: {count}")
#         con.commit()
#         return jsonify({"status": "FLAGGED"})

#     con.commit()
#     return jsonify({"status": "SUCCESS"})

# # Dashboard
# @app.route("/dashboard")
# def dashboard():
#     cur = db().cursor()
#     used = cur.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
#     flagged = cur.execute("SELECT COUNT(*) FROM users WHERE flagged=1").fetchone()[0]
#     return render_template("dashboard.html", used=used, flagged=flagged)

# # Export CSV
# @app.route("/export")
# def export():
#     cur = db().cursor()
#     rows = cur.execute("SELECT * FROM logs").fetchall()

#     with open("logs.csv", "w", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["ID", "QR", "TOKEN", "TIME"])
#         writer.writerows(rows)

#     return send_file("logs.csv", as_attachment=True)

# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=10000)


from flask import Flask, request, jsonify, render_template,send_file
import sqlite3, requests
import csv


app = Flask(__name__)

BOT_TOKEN = "8340443383:AAFLXTtG26gGUeleYbOk3h3xurnP0SH2tiw"
CHAT_ID = "1275016992"

def db():
    return sqlite3.connect("snacks.db", check_same_thread=False)

def telegram(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=3)
    except:
        pass

@app.route("/")
def home():
    return render_template("scan.html")

# ------------------------
# Submit Name API
# ------------------------
@app.route("/submit", methods=["POST"])
def submit():
    data = request.json
    name = data.get("name", "").strip()

    if name == "":
        return jsonify({"status": "INVALID"})

    con = db()
    cur = con.cursor()

    # Check duplicate
    cur.execute("SELECT id FROM snacks WHERE name = ?", (name,))
    exists = cur.fetchone()

    if exists:
        telegram(f"⚠ DUPLICATE SNACK ENTRY ATTEMPT\nName: {name}")
        return jsonify({
            "status": "DUPLICATE",
            "message": "This name has already taken snacks"
        })

    # Insert new entry
    cur.execute("INSERT INTO snacks (name) VALUES (?)", (name,))
    con.commit()

    return jsonify({
        "status": "SUCCESS",
        "message": "You can get your snacks"
    })

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/dashboard-data")
def dashboard_data():
    con = db()
    cur = con.cursor()

    rows = cur.execute(
        "SELECT name, time FROM snacks ORDER BY time DESC"
    ).fetchall()

    return jsonify([
        {"name": r[0], "time": r[1]} for r in rows
    ])


@app.route("/export")
def export():
    con = db()
    cur = con.cursor()

    rows = cur.execute(
        "SELECT name, time FROM snacks ORDER BY time DESC"
    ).fetchall()

    with open("snacks_records.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Time"])
        writer.writerows(rows)

    return send_file("snacks_records.csv", as_attachment=True)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000, debug=True)
