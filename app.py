from flask import Flask, request, jsonify

app = Flask(__name__)

# メモリ上に「最新の命令」を一時保存（Render がスリープする場合は後でDBに変える前提）
latest_command = {"command": None, "userId": None, "timestamp": None}


@app.route("/", methods=["GET"])
def root():
    # 動作確認用
    return "LINE webhook server is running.", 200


@app.route("/webhook", methods=["POST"])
def webhook():
    """
    LINE からの Webhook を受け取る入口
    """
    global latest_command
    data = request.get_json()
    print("===== Webhook 受信 =====")
    print(data)

    try:
        events = data.get("events", [])
        for ev in events:
            if ev.get("type") == "message" and ev.get("message", {}).get("type") == "text":
                text = ev["message"]["text"]
                user_id = ev["source"].get("userId")
                latest_command = {
                    "command": text,
                    "userId": user_id,
                    "timestamp": ev.get("timestamp")
                }
                print("---- 解析結果 ----")
                print("ユーザーID:", user_id)
                print("メッセージ :", text)
    except Exception as e:
        print("解析中にエラー:", e)

    # LINEには必ず200を返す
    return "OK", 200


@app.route("/get_command", methods=["GET"])
def get_command():
    """
    農場PC（将来はSIM7080経由）から命令を取りに来るための入口。
    一度返したら消す仕様にしておく（使い捨て）。
    """
    global latest_command
    if latest_command["command"] is None:
        return jsonify({"command": None}), 200

    cmd = latest_command
    # 一度渡したら消す
    latest_command = {"command": None, "userId": None, "timestamp": None}
    return jsonify(cmd), 200


if __name__ == "__main__":
    # ローカルで試すとき用
    app.run(host="0.0.0.0", port=5000)
