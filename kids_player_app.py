import functools
import http.server
import json
import os
import socketserver
import threading
import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="KidStream AI • Safe Cinema",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Background HTTP Range Server for Smooth Local Video Streaming ---
class QuietRangeHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()


@st.cache_resource
def start_media_server(directory: str) -> int:
    os.makedirs(directory, exist_ok=True)
    handler = functools.partial(QuietRangeHandler, directory=directory)
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.allow_reuse_address = True
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return port


# --- Netflix-Inspired Vibrant Cinema Styling ---
st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top right, #2a0818 0%, #141414 45%, #0b0d17 100%);
            color: #f8fafc;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #18181b 0%, #09090b 100%);
            border-right: 1px solid rgba(229, 9, 20, 0.35);
        }
        section[data-testid="stSidebar"] * {
            color: #f1f5f9 !important;
        }
        .netflix-hero {
            background: linear-gradient(115deg, #e50914 0%, #b81d24 38%, #4c1d95 78%, #0f172a 100%);
            padding: 26px 32px;
            border-radius: 20px;
            color: #ffffff;
            box-shadow: 0 14px 36px rgba(229, 9, 20, 0.32);
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.16);
        }
        .netflix-badge {
            display: inline-block;
            background: rgba(0, 0, 0, 0.45);
            border: 1px solid rgba(255, 255, 255, 0.35);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .netflix-hero h1 {
            margin: 0 0 8px 0;
            font-size: 2.25rem;
            font-weight: 900;
            letter-spacing: -0.5px;
        }
        .netflix-hero p {
            margin: 0;
            font-size: 1.02rem;
            color: #f8fafc;
            opacity: 0.94;
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, #1f2433 0%, #161923 100%);
            border-radius: 16px;
            padding: 14px 18px;
            border-left: 5px solid #e50914;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
        }
        div[data-testid="stMetric"] label {
            color: #cbd5e1 !important;
            font-weight: 600 !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: 800 !important;
        }
        .section-heading {
            font-size: 1.25rem;
            font-weight: 800;
            color: #ffffff;
            margin: 14px 0 8px 0;
            letter-spacing: 0.2px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Sidebar Controls ---
with st.sidebar:
    st.markdown("## 🍿 KidStream Control Studio")
    movie_id = st.text_input("Movie ID", value="62fa8fa7-d9bc-4398-994e-8b05736d7885")

    default_video = os.path.join("static", f"{movie_id}.mp4")
    if not os.path.exists(default_video):
        default_video = os.path.join("downloads", f"{movie_id}.mp4")

    video_path = st.text_input("Video File Path", value=default_video)
    manifest_path = st.text_input("Manifest JSON Path", value=f"playback_manifest_{movie_id}.json")

    st.markdown("### 🛡️ Censor Enforcement")
    kids_safe = st.toggle("Kids-Safe Mode (Live Blur / Mute / Skip)", value=True)
    force_blur_violence = st.toggle("Force Blur on All Violence / Gore Scenes", value=True)
    blur_px = st.slider("Violence Blur Intensity (px)", min_value=12, max_value=45, value=28, step=2)

    st.markdown("---")
    st.markdown(
        "**Active Protection Rules**\n"
        "- 🌫️ **Violence / Gore / Nudity:** Real-time Gaussian blur overlay\n"
        "- 🔇 **Profanity / Abuse:** Instant audio mute\n"
        "- ⏭️ **Extreme Segments:** Auto-skip past end timestamp"
    )

# --- Netflix-Style Hero Banner ---
st.markdown(
    """
    <div class="netflix-hero">
        <div class="netflix-badge">● AI AUTO-CENSOR STREAMING ENGINE</div>
        <h1>🎬 KidStream Safe Cinema</h1>
        <p>Watch full movies with real-time AI scene blurring, profanity muting, and scene analytics — zero re-encoding required.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not os.path.exists(video_path):
    st.error(f"Video file not found: `{video_path}`")
    st.stop()

raw_rules = []
if os.path.exists(manifest_path):
    with open(manifest_path, "r", encoding="utf-8") as f:
        raw_rules = json.load(f)
else:
    st.warning(f"Manifest JSON not found at `{manifest_path}`.")

# Normalize rules so violence/gore/nudity scenes always trigger 'blur' when enabled
rules = []
for r in raw_rules:
    item = dict(r)
    cat = str(item.get("category", "flagged")).lower()
    if force_blur_violence and any(k in cat for k in ("violence", "gore", "blood", "weapon", "fight", "nudity")):
        item["action"] = "blur"
    elif any(k in cat for k in ("profanity", "abuse", "audio")):
        item["action"] = "mute"
    rules.append(item)

blur_rules = [r for r in rules if r.get("action") == "blur"]
mute_rules = [r for r in rules if r.get("action") == "mute"]
skip_rules = [r for r in rules if r.get("action") == "skip"]
total_protected_sec = round(sum(max(0.0, float(r["end"]) - float(r["start"])) for r in rules), 1)

# --- Colorful KPI Cards ---
k1, k2, k3, k4 = st.columns(4)
k1.metric("🎞️ Flagged Windows", len(rules))
k2.metric("🌫️ Blurred Violence Scenes", len(blur_rules))
k3.metric("🔇 Muted Audio Windows", len(mute_rules))
k4.metric("⏱️ Protected Duration", f"{total_protected_sec}s")

st.write("")

# Serve the parent folder of video_path over local HTTP range server
media_dir = os.path.abspath(os.path.dirname(video_path) or ".")
media_file = os.path.basename(video_path)
port = start_media_server(media_dir)
video_url = f"http://127.0.0.1:{port}/{media_file}"

# --- Interactive HTML5 Cinema Player with Live Blur, Mute & Jump Pills ---
quick_pills_html = ""
for idx, r in enumerate(rules[:12], start=1):
    s_val = float(r["start"])
    cat_label = str(r.get("category", "scene")).upper()
    act_label = str(r.get("action", "blur")).upper()
    pill_color = "#ec4899" if act_label == "BLUR" else ("#06b6d4" if act_label == "MUTE" else "#f59e0b")
    quick_pills_html += (
        f'<button onclick="jumpToScene({max(0.0, s_val - 1.5):.2f})" '
        f'style="background:{pill_color}; color:#fff; border:none; border-radius:999px; '
        f'padding:6px 12px; margin:4px; font-size:12px; font-weight:700; cursor:pointer;">'
        f'#{idx} {cat_label} @ {s_val:.1f}s ({act_label})</button>'
    )

player_html = f"""
<div style="max-width: 1120px; margin: auto; font-family: 'Segoe UI', sans-serif; background: linear-gradient(160deg, #18181b 0%, #09090b 100%); padding: 18px; border-radius: 18px; border: 1px solid rgba(229,9,20,0.45); box-shadow: 0 18px 40px rgba(0,0,0,0.55); color: #fff;">
  <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 16px; margin-bottom: 12px; border-radius: 12px; background: linear-gradient(90deg, #e50914 0%, #7c3aed 55%, #0284c7 100%);">
    <div style="font-weight: 800; font-size: 14px;">
      {"🛡️ KIDS-SAFE PROTECTION ACTIVE" if kids_safe else "⚠️ UNFILTERED PREVIEW MODE"} &nbsp;|&nbsp; Blur Strength: {blur_px}px
    </div>
    <div id="liveBadge" style="background: rgba(0,0,0,0.65); padding: 5px 14px; border-radius: 999px; font-weight: 800; font-size: 13px;">
      🟢 Safe Playback
    </div>
  </div>

  <div style="position: relative; width: 100%; overflow: hidden; border-radius: 14px; background: #000;">
    <video id="cinemaVideo" controls playsinline preload="metadata" crossorigin="anonymous"
           style="width: 100%; display: block; transition: filter 0.08s linear, transform 0.08s linear;">
      <source src="{video_url}" type="video/mp4">
    </video>
    <div id="blurOverlayBanner"
         style="display: none; position: absolute; top: 18px; left: 50%; transform: translateX(-50%);
                background: rgba(229, 9, 20, 0.92); color: #fff; padding: 8px 18px; border-radius: 999px;
                font-weight: 800; font-size: 13px; letter-spacing: 0.5px; pointer-events: none;
                box-shadow: 0 6px 18px rgba(0,0,0,0.45);">
      🌫️ VIOLENCE / SENSITIVE SCENE BLURRED
    </div>
  </div>

  <div style="margin-top: 12px;">
    <div style="font-size: 12px; color: #cbd5e1; font-weight: 700; margin-bottom: 4px;">
      ⚡ QUICK-JUMP TO FLAGGED SCENES (Jumps 1.5s before scene to preview live blur):
    </div>
    <div>{quick_pills_html}</div>
  </div>
</div>

<script>
  const vid = document.getElementById("cinemaVideo");
  const badge = document.getElementById("liveBadge");
  const overlay = document.getElementById("blurOverlayBanner");
  const kidsSafe = {str(kids_safe).lower()};
  const blurPx = {int(blur_px)};
  const rules = {json.dumps(rules)};

  function jumpToScene(sec) {{
    vid.currentTime = sec;
    vid.play();
  }}

  function applyCensorRules() {{
    if (!kidsSafe) {{
      vid.muted = false;
      vid.style.filter = "none";
      vid.style.transform = "scale(1.0)";
      overlay.style.display = "none";
      badge.textContent = "⚪ Unfiltered Mode";
      return;
    }}

    const t = vid.currentTime;
    let shouldMute = false;
    let shouldBlur = false;
    let activeCat = "";

    for (const r of rules) {{
      const s = Number(r.start);
      const e = Number(r.end);
      if (t >= s && t <= e) {{
        if (r.action === "blur") {{
          shouldBlur = true;
          activeCat = (r.category || "violence").toUpperCase();
        }} else if (r.action === "mute") {{
          shouldMute = true;
          activeCat = (r.category || "audio").toUpperCase();
        }} else if (r.action === "skip") {{
          vid.currentTime = e + 0.05;
          badge.textContent = "⏭️ Skipped to " + e.toFixed(1) + "s";
          return;
        }}
      }}
    }}

    vid.muted = shouldMute;
    if (shouldBlur) {{
      vid.style.filter = `blur(${{blurPx}}px) brightness(0.85)`;
      vid.style.transform = "scale(1.04)";
      overlay.style.display = "block";
      overlay.textContent = `🌫️ ${{activeCat}} SCENE BLURRED (${{blurPx}}px)`;
      badge.textContent = `🌫️ Blurring ${{activeCat}}`;
    }} else {{
      vid.style.filter = "none";
      vid.style.transform = "scale(1.0)";
      overlay.style.display = "none";
      badge.textContent = shouldMute ? `🔇 Muted (${{activeCat}})` : "🟢 Safe Playback";
    }}
  }}

  vid.addEventListener("timeupdate", applyCensorRules);
  vid.addEventListener("seeked", applyCensorRules);
</script>
"""

components.html(player_html, height=690)

# --- Interactive Netflix-Style Analytics Visualizations ---
if rules:
    df_rules = pd.DataFrame(rules)
    df_rules["start"] = df_rules["start"].astype(float)
    df_rules["end"] = df_rules["end"].astype(float)
    df_rules["duration_sec"] = (df_rules["end"] - df_rules["start"]).round(2)
    df_rules["category"] = df_rules["category"].fillna("flagged").str.title()
    df_rules["action"] = df_rules["action"].fillna("blur").str.upper()

    st.markdown('<div class="section-heading">📊 Scene Censor Analytics & Timeline</div>', unsafe_allow_html=True)
    col_left, col_right = st.columns([2, 1])

    with col_left:
        fig_timeline = px.bar(
            df_rules,
            x="start",
            y="duration_sec",
            color="action",
            hover_data=["start", "end", "category", "action"],
            title="Flagged Scene Timeline (Timestamp vs. Blur/Mute Duration)",
            labels={"start": "Movie Timestamp (sec)", "duration_sec": "Duration (sec)", "action": "Action"},
            color_discrete_map={"BLUR": "#e50914", "MUTE": "#06b6d4", "SKIP": "#f59e0b"},
        )
        fig_timeline.update_layout(
            paper_bgcolor="rgba(22,25,35,0.9)",
            plot_bgcolor="rgba(15,17,26,0.9)",
            font_color="#f8fafc",
            height=340,
            margin=dict(l=20, r=20, t=45, b=20),
        )
        st.plotly_chart(fig_timeline, use_container_width=True)

    with col_right:
        cat_counts = df_rules.groupby(["category", "action"], as_index=False)["duration_sec"].sum()
        fig_donut = px.pie(
            cat_counts,
            names="category",
            values="duration_sec",
            hole=0.55,
            title="Protected Time by Category (sec)",
            color_discrete_sequence=["#e50914", "#8b5cf6", "#06b6d4", "#f59e0b"],
        )
        fig_donut.update_layout(
            paper_bgcolor="rgba(22,25,35,0.9)",
            font_color="#f8fafc",
            height=340,
            margin=dict(l=20, r=20, t=45, b=20),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with st.expander("📋 Full Censor Manifest Table", expanded=False):
        st.dataframe(df_rules, use_container_width=True)