from datetime import datetime, timedelta

from streamlit_cookies_controller import CookieController
import requests
import streamlit as st

API_BASE = "http://localhost:8000"

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Snaply",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0f0f0f;
    color: #f0ede8;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif;
    color: #f0ede8;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #1a1a1a;
    border-right: 1px solid #2e2e2e;
}

/* Buttons */
.stButton > button {
    background-color: #d4a853;
    color: #0f0f0f;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    border: none;
    border-radius: 4px;
    padding: 0.5rem 1.2rem;
    transition: background 0.2s;
}
.stButton > button:hover {
    background-color: #c49340;
    color: #0f0f0f;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextArea textarea {
    background-color: #1e1e1e;
    color: #d4a853;              /* ← gold text */
    border: 1px solid #3a3a3a;
    border-radius: 4px;
    caret-color: #d4a853;        /* ← gold cursor too */
}

/* Placeholder text slightly dimmer */
.stTextInput > div > div > input::placeholder,
.stTextArea textarea::placeholder {
    color: #8a6d2f;
}

/* Post cards */
.post-card {
    background: #1a1a1a;
    border: 1px solid #2e2e2e;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1.2rem;
    color: #f0ede8;        /* ← main text white */
}
.post-meta {
    font-size: 0.78rem;
    color: #d4a853;        /* ← gold for date/meta */
    margin-top: 0.4rem;
}
.post-caption {
    margin: 0.6rem 0 0.4rem;
    font-size: 0.95rem;
    color: #f0ede8;        /* ← white for caption */
}
.owner-badge {
    background: #d4a853;
    color: #0f0f0f;
    font-size: 0.65rem;
    font-weight: 600;
    border-radius: 3px;
    padding: 1px 6px;
    margin-left: 6px;
    vertical-align: middle;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #1e1e1e;
    border: 1px dashed #3a3a3a;
    border-radius: 6px;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    background-color: #1a1a1a;
    border-radius: 4px 4px 0 0;
    color: #888;
    font-family: 'DM Sans', sans-serif;
}
.stTabs [aria-selected="true"] {
    background-color: #d4a853 !important;
    color: #0f0f0f !important;
}

/* Divider */
hr {
    border-color: #2e2e2e;
}
</style>
""",
    unsafe_allow_html=True,
)

# ── Session state defaults ─────────────────────────────────────────────────────
for key, default in [
    ("token", None),
    ("user_email", None),
    ("page", "Login"),
]:
    if key not in st.session_state:
        st.session_state[key] = default

cookie_manager = CookieController()
token = cookie_manager.get("token")
if not st.session_state.token:
    token = cookie_manager.get("token")
    if token:
        st.session_state.token = token
        st.session_state.page = "Feed"
        st.rerun()

# ── Helpers ────────────────────────────────────────────────────────────────────
def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


def api_post(path, **kwargs):
    return requests.post(f"{API_BASE}{path}", **kwargs)


def api_get(path, **kwargs):
    return requests.get(f"{API_BASE}{path}", headers=auth_headers(), **kwargs)


def api_delete(path, **kwargs):
    return requests.delete(f"{API_BASE}{path}", headers=auth_headers(), **kwargs)


# ── Auth pages ─────────────────────────────────────────────────────────────────
def page_login():
    st.markdown("## Sign in to **Snaply**")
    st.markdown(
        "<p style='color:#888;margin-top:-0.6rem'>Your visual feed, beautifully simple.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    email = st.text_input("Email", placeholder="you@example.com")
    password = st.text_input("Password", type="password", placeholder="••••••••")

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("Login", use_container_width=True):
            resp = api_post(
                "/auth/jwt/login",
                data={"username": email, "password": password},
            )
            if resp.status_code == 200:
                token = resp.json()["access_token"]
                cookie_manager.set("token", token)
                st.session_state.token = token
                st.session_state.user_email = email
                st.session_state.page = "Feed"
                st.rerun()
            else:
                st.error("Invalid credentials. Please try again.")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("No account? Register →", use_container_width=True):
            st.session_state.page = "Register"
            st.rerun()


def page_register():
    st.markdown("## Create your account")
    st.markdown(
        "<p style='color:#888;margin-top:-0.6rem'>Join Snaply today.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    email = st.text_input("Email", placeholder="you@example.com")
    password = st.text_input(
        "Password", type="password", placeholder="Min 8 characters"
    )
    confirm = st.text_input(
        "Confirm password", type="password", placeholder="Re-enter password"
    )

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("Register", use_container_width=True):
            if password != confirm:
                st.error("Passwords do not match.")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters.")
            else:
                resp = api_post(
                    "/auth/register",
                    json={"email": email, "password": password},
                )
                if resp.status_code in (200, 201):
                    st.success("Account created! Please log in.")
                    st.session_state.page = "Login"
                    st.rerun()
                else:
                    detail = resp.json().get("detail", "Registration failed.")
                    st.error(str(detail))
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Already have an account? Login →", use_container_width=True):
            st.session_state.page = "Login"
            st.rerun()


# ── Feed page ──────────────────────────────────────────────────────────────────
def page_feed():
    st.markdown("## 📸 Feed")
    resp = api_get("/feed")
    if resp.status_code != 200:
        st.error("Could not load feed.")
        return

    posts = resp.json().get("posts", [])
    if not posts:
        st.info("No posts yet. Be the first to upload something!")
        return

    for post in posts:
        with st.container():
            st.markdown(
                f"""<div class="post-card">
                    <span style="font-weight:500">{post['email']}</span>
                    {"<span class='owner-badge'>YOU</span>" if post['is_owner'] else ""}
                    <div class="post-meta">{post['created_at'][:19].replace('T', ' at ')}</div>
                    {"<p class='post-caption'>" + post['caption'] + "</p>" if post['caption'] else ""}
                </div>""",
                unsafe_allow_html=True,
            )

            if post["file_type"] == "image":
                st.image(post["url"], use_container_width=True)
            else:
                st.video(post["url"])

            if post["is_owner"]:
                if st.button("🗑 Delete", key=f"del_{post['id']}"):
                    del_resp = api_delete(f"/posts/{post['id']}")
                    if del_resp.status_code == 200:
                        st.success("Post deleted.")
                        st.rerun()
                    else:
                        st.error("Failed to delete post.")
            st.markdown("---")


# ── Upload page ────────────────────────────────────────────────────────────────
def page_upload():
    st.markdown("## ⬆️ Upload")
    st.markdown(
        "<p style='color:#888;margin-top:-0.6rem'>Share a photo or video with your caption.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    file = st.file_uploader(
        "Choose an image or video",
        type=["jpg", "jpeg", "png", "gif", "webp", "mp4", "mov", "avi"],
    )
    caption = st.text_area(
        "Caption (optional)", placeholder="Say something about this…", max_chars=300
    )

    if st.button("Upload", use_container_width=False):
        if not file:
            st.warning("Please select a file first.")
        else:
            with st.spinner("Uploading…"):
                resp = requests.post(
                    f"{API_BASE}/upload",
                    headers=auth_headers(),
                    files={"file": (file.name, file.getvalue(), file.type)},
                    data={"caption": caption},
                )
            if resp.status_code == 200:
                st.success("Uploaded successfully! Head to the Feed to see it.")
                st.balloons()
            else:
                detail = resp.json().get("detail", "Upload failed.")
                st.error(str(detail))


# ── Sidebar nav ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("# 📸 Snaply")
    st.markdown(
        "<p style='color:#888;font-size:0.85rem'>Visual sharing, refined.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    if st.session_state.token:
        st.markdown(
            f"<p style='color:#d4a853;font-size:0.85rem'>Logged in as<br><b>{st.session_state.user_email}</b></p>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        for label, icon in [("Feed", "🏠"), ("Upload", "⬆️")]:
            if st.button(
                f"{icon}  {label}", use_container_width=True, key=f"nav_{label}"
            ):
                st.session_state.page = label
                st.rerun()

        st.markdown("---")
        if st.button("🚪  Logout", use_container_width=True):
            cookie_manager.remove("token")  # ← add this
            st.session_state.token = None
            st.session_state.user_email = None
            st.session_state.page = "Login"
            st.rerun()
    else:
        for label in ["Login", "Register"]:
            if st.button(label, use_container_width=True, key=f"nav_{label}"):
                st.session_state.page = label
                st.rerun()

# ── Route ──────────────────────────────────────────────────────────────────────
if not st.session_state.token and st.session_state.page not in ("Login", "Register"):
    st.session_state.page = "Login"

page = st.session_state.page

if page == "Login":
    page_login()
elif page == "Register":
    page_register()
elif page == "Feed":
    page_feed()
elif page == "Upload":
    page_upload()
