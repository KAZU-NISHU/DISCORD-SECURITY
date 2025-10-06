from flask import Flask, render_template, request, redirect, session
import json

app = Flask(__name__)

app.secret_key="YOUR_SECRET_KEY"
ADMIN_PASSWORD="admin123"
DATA_FILE="security_data.json"

def load_data():
    with open(DATA_FILE,"r") as f:
        return json.load(f)
def save_data(d):
    with open(DATA_FILE,"w") as f:
        json.dump(d,f,indent=4)

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        password=request.form.get("password")
        if password==ADMIN_PASSWORD:
            session["admin"]=True
            return redirect("/")
        return "Wrong password!"
    return '''<form method="POST">Password: <input type="password" name="password"><button type="submit">Login</button></form>'''

@app.route("/",methods=["GET","POST"])
def index():
    if not session.get("admin"):
        return redirect("/login")
    data=load_data()
    if request.method=="POST":
        data["SPAM_LIMIT"]=int(request.form.get("spam_limit",5))
        data["SPAM_INTERVAL"]=int(request.form.get("spam_interval",5))
        data["MUTE_DURATION"]=int(request.form.get("mute_duration",60))
        data["RAID_JOIN_LIMIT"]=int(request.form.get("raid_limit",5))
        data["RAID_INTERVAL"]=int(request.form.get("raid_interval",10))
        data["log_channel"]=request.form.get("log_channel","security-logs")
        save_data(data)
        return redirect("/")
    return render_template("index.html",data=data)


@app.route("/add_badword",methods=["POST"])
def add_badword():
    word=request.form.get("badword")
    data=load_data()
    if word.lower() not in data["bad_words"]:
        data["bad_words"].append(word.lower())
        save_data(data)
    return redirect("/")

@app.route("/remove_badword/<word>")
def remove_badword(word):
    data=load_data()
    if word.lower() in data["bad_words"]:
        data["bad_words"].remove(word.lower())
        save_data(data)
    return redirect("/")

if __name__ == "__main__":
    from waitress import serve
    serve(app, host="0.0.0.0", port=1000)

