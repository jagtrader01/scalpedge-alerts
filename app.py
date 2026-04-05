from flask import Flask, request, jsonify
import requests, os

app = Flask(__name__)

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT  = os.environ.get("TELEGRAM_CHAT_ID")

GRADE    = {10:"A",9:"A",8:"B",7:"B"}
D_EMOJI  = {"BULL":"🟢","BEAR":"🔴"}
S_EMOJI  = {"ASIAN":"🌙","PRE-NY":"🌅","NY OPEN":"🔔","MID-DAY":"☀️","OFF-HOURS":"💤"}
MIN_SCORE = {"MES":6,"MNQ":7,"MCL":7}
TP = {"MES":"4pts","MNQ":"15pts","MCL":"$0.12"}
SL = {"MES":"8pts","MNQ":"30pts","MCL":"$0.24"}

def send(text):
    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={"chat_id":CHAT,"text":text,"parse_mode":"HTML"}
    )

@app.route("/alert", methods=["POST"])
def alert():
    d     = request.get_json(force=True) or {}
    inst  = d.get("instrument","MES").upper()
    score = int(d.get("score",0))
    direc = d.get("direction","BULL").upper()
    sess  = d.get("session","UNKNOWN").upper()
    price = d.get("price","")
    fakeout = d.get("fakeout","CLEAR").upper()
    if score < MIN_SCORE.get(inst,7):
        return jsonify({"status":"skipped"})
    if fakeout == "WARNING":
        return jsonify({"status":"skipped"})
    grade = GRADE.get(score,"B")
    star  = "⭐ " if grade == "A" else ""
    msg = (
        f"{D_EMOJI.get(direc,'⚪')} <b>{inst} {direc}</b>"
        f"{' @ '+str(price) if price else ''}\n"
        f"<b>{star}Grade {grade} — {score}/10</b>\n"
        f"{S_EMOJI.get(sess,'📊')} {sess}\n"
        f"TP {TP.get(inst,'')}  |  SL {SL.get(inst,'')}"
    )
    send(msg)
    return jsonify({"status":"sent"})

@app.route("/health")
def health():
    return jsonify({"status":"running"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
