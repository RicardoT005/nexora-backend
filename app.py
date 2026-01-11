from flask import Flask, jsonify, request
from flask_mysqldb import MySQL
from flask_cors import CORS
from config import DB_CONFIG

app = Flask(__name__)
CORS(app)

app.config["MYSQL_HOST"] = DB_CONFIG["host"]
app.config["MYSQL_USER"] = DB_CONFIG["user"]
app.config["MYSQL_PASSWORD"] = DB_CONFIG["password"]
app.config["MYSQL_DB"] = DB_CONFIG["database"]

mysql = MySQL(app)

@app.route("/posts", methods=["GET"])
def get_posts():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM posts ORDER BY created_at DESC")
    data = cur.fetchall()
    cur.close()
    return jsonify(data)
    
@app.route("/posts", methods=["POST"])
def create_post():
    data = request.json
    content = data.get("content")

    if not content:
        return jsonify({"error": "Contenido vacío"}), 400

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO posts (content) VALUES (%s)", (content,))
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Publicación creada correctamente"}), 201
    
@app.route("/likes/<int:post_id>", methods=["POST"])
def add_like(post_id):
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO likes (post_id) VALUES (%s)", (post_id,))
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Like agregado"}), 201
    
@app.route("/comments/<int:post_id>", methods=["POST"])
def add_comment(post_id):
    data = request.json
    comment = data.get("comment")

    if not comment:
        return jsonify({"error": "Comentario vacío"}), 400

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO comments (post_id, comment) VALUES (%s, %s)",
        (post_id, comment)
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Comentario agregado"}), 201
    
@app.route("/stats/<int:post_id>", methods=["GET"])
def post_stats(post_id):
    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) FROM likes WHERE post_id=%s", (post_id,))
    likes = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM comments WHERE post_id=%s", (post_id,))
    comments = cur.fetchone()[0]

    cur.close()

    return jsonify({
        "likes": likes,
        "comments": comments
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

