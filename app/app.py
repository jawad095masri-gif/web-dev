import flask
import os

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))

app = flask.Flask(__name__, template_folder=template_dir, static_folder=static_dir)
@app.route("/")
def home():
    return flask.render_template("Home.html")
@app.route("/signandlog")
def signandlog():
    return flask.render_template("signandlog.html")
@app.route("/contact")
def contact():
    return flask.render_template("contact.html")
if __name__ == "__main__":
    app.run(debug=True)
