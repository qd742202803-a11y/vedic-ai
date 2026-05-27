from flask import Flask, request, render_template
import swisseph as swe
from datetime import datetime

app = Flask(__name__)

# Lahiri ayanamsa
swe.set_sid_mode(swe.SIDM_LAHIRI)

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer",
    "Leo", "Virgo", "Libra", "Scorpio",
    "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

# =========================
# 行星位置
# =========================

def get_planet_positions(jd):

    planets = {
        "Sun": swe.SUN,
        "Moon": swe.MOON,
        "Mars": swe.MARS,
        "Mercury": swe.MERCURY,
        "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS,
        "Saturn": swe.SATURN,
        "Rahu": swe.MEAN_NODE
    }

    positions = {}

    for name, pid in planets.items():

        pos = swe.calc_ut(jd, pid)[0][0]

        positions[name] = pos

    return positions

# =========================
# 星座
# =========================

def get_sign(deg):
    return SIGNS[int(deg / 30)]

# =========================
# Navamsa D9
# =========================

def navamsa_sign(deg):

    sign = int(deg / 30)

    remainder = deg % 30

    nav = int(remainder / (30 / 9))

    d9 = (sign * 9 + nav) % 12

    return SIGNS[d9]

# =========================
# 旧爱评分系统
# =========================

def ex_return_score(positions):

    score = 0

    venus = positions["Venus"]
    moon = positions["Moon"]
    saturn = positions["Saturn"]
    rahu = positions["Rahu"]

    # Venus Scorpio/Pisces
    venus_sign = int(venus / 30)

    if venus_sign in [7, 11]:
        score += 20

    # Saturn karmic return
    if abs(venus - saturn) < 10:
        score += 20

    # Rahu emotional obsession
    if abs(moon - rahu) < 10:
        score += 20

    # D9 karmic
    d9 = navamsa_sign(venus)

    if d9 in ["Scorpio", "Pisces"]:
        score += 20

    # Bonus
    score += 10

    return min(score, 95)

# =========================
# 首页
# =========================

@app.route("/")
def home():

    return render_template("index.html")

# =========================
# 结果页
# =========================

@app.route("/result", methods=["POST"])
def result():

    year = int(request.form["year"])
    month = int(request.form["month"])
    day = int(request.form["day"])
    hour = int(request.form["hour"])
    minute = int(request.form["minute"])

    jd = swe.julday(
        year,
        month,
        day,
        hour + minute / 60
    )

    positions = get_planet_positions(jd)

    score = ex_return_score(positions)

    if score >= 80:
        conclusion = "Extremely high probability of ex returning."
    elif score >= 60:
        conclusion = "Strong karmic reconnection likely."
    elif score >= 40:
        conclusion = "Possible temporary reconnection."
    else:
        conclusion = "Low probability."

    return render_template(
        "result.html",
        score=score,
        conclusion=conclusion,
        positions=positions,
        signs=get_sign
    )

# =========================
# Run
# =========================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
