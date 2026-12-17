import os

from flask import Flask, render_template
from api.status import status_bp
from api.routes import routes_bp
from api.events import events_bp

app = Flask(__name__)
app.register_blueprint(status_bp)
app.register_blueprint(routes_bp)
app.register_blueprint(events_bp)


@app.route("/")
def home():
    return render_template("index.html", camera_url=os.environ.get("LAUNDRYBOT_CAMERA_EMBED_URL"))


if __name__ == "__main__":
    app.run()
