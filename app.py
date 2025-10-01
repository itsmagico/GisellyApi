from flask import Flask, request, jsonify
import requests
import os
from datetime import datetime, timezone

app = Flask(__name__)

DISCORD_API_BASE = "https://discord.com/api/v10"

# Converte o ID (snowflake) em data/hora
def snowflake_to_datetime(snowflake: str) -> str:
    try:
        s = int(snowflake)
        ts = (s >> 22) + 1420070400000
        return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat()
    except Exception:
        return None

# Monta URL de imagem
def make_image_url(resource: str, id: str, hash_value: str, size: int = 1024) -> str:
    if not hash_value:
        return None
    fmt = "png"
    if hash_value.startswith("a_"):
        fmt = "gif"
    return f"https://cdn.discordapp.com/{resource}/{id}/{hash_value}.{fmt}?size={size}"

@app.route("/userinfo", methods=["GET"])
def userinfo():
    token = request.args.get("authtoken")
    user_id = request.args.get("userid")
    infoname = request.args.get("infoname")

    if not token:
        return jsonify({"error": "Faltando authtoken"}), 400
    if not user_id:
        return jsonify({"error": "Faltando userid"}), 400
    if not infoname:
        return jsonify({"error": "Faltando infoname"}), 400

    url = f"{DISCORD_API_BASE}/users/{user_id}"
    headers = {"Authorization": f"Bot {token}"}

    resp = requests.get(url, headers=headers)
    if resp.status_code == 401:
        return jsonify({"error": "Token inválido"}), 401
    if resp.status_code == 404:
        return jsonify({"error": "Usuário não encontrado"}), 404
    if not resp.ok:
        return jsonify({"error": "Erro Discord API", "status": resp.status_code}), 502

    u = resp.json()

    # Lista de até 10 informações
    infos = {
        "id": u.get("id"),
        "username": u.get("username"),
        "global_name": u.get("global_name"),
        "discriminator": u.get("discriminator"),
        "avatar_url": make_image_url("avatars", u.get("id"), u.get("avatar")),
        "banner_url": make_image_url("banners", u.get("id"), u.get("banner")),
        "accent_color": u.get("accent_color"),
        "bot": u.get("bot"),
        "public_flags": u.get("public_flags"),
        "created_at": snowflake_to_datetime(u.get("id"))
    }

    if infoname not in infos:
        return jsonify({"error": f"infoname inválido. Use um desses: {list(infos.keys())}"}), 400

    return jsonify({infoname: infos[infoname]}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
