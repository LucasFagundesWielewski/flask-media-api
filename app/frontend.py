import streamlit as st
import requests
import base64
import urllib.parse

st.set_page_config(page_title="Simple Social", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .post-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .user-email {
        color: #1f1f1f;
        font-weight: 600;
        font-size: 1rem;
    }
    .post-date {
        color: #6b7280;
        font-size: 0.875rem;
    }
    </style>
""", unsafe_allow_html=True)

if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #1f1f1f; margin-bottom: 2rem;'>Welcome to Simple Social</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #6b7280; margin-bottom: 2rem;'>Connect and share with your community</p>", unsafe_allow_html=True)
        
        with st.container():
            email = st.text_input("Email Address", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")

            if email and password:
                st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
                btn_col1, btn_col2 = st.columns(2)

                with btn_col1:
                    if st.button("Login", type="primary", use_container_width=True):
                        login_data = {"username": email, "password": password}
                        response = requests.post("http://localhost:8000/auth/jwt/login", data=login_data)

                        if response.status_code == 200:
                            token_data = response.json()
                            st.session_state.token = token_data["access_token"]

                            user_response = requests.get("http://localhost:8000/users/me", headers=get_headers())
                            if user_response.status_code == 200:
                                st.session_state.user = user_response.json()
                                st.rerun()
                            else:
                                st.error("Failed to get user info")
                        else:
                            st.error("Invalid email or password")

                with btn_col2:
                    if st.button("Sign Up", type="secondary", use_container_width=True):
                        signup_data = {"email": email, "password": password}
                        response = requests.post("http://localhost:8000/auth/register", json=signup_data)

                        if response.status_code == 201:
                            st.success("Account created! Please login.")
                        else:
                            error_detail = response.json().get("detail", "Registration failed")
                            st.error(f"Registration failed: {error_detail}")
            else:
                st.info("Please enter your credentials to continue")


def upload_page():
    st.markdown("<h2 style='color: #1f1f1f; margin-bottom: 1.5rem;'>Share Your Moment</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col2:
        uploaded_file = st.file_uploader("Choose your media file", type=['png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov', 'mkv', 'webm'])
        caption = st.text_area("Add a caption", placeholder="What's on your mind?", height=100)

        if uploaded_file:
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            if st.button("Share Post", type="primary", use_container_width=True):
                with st.spinner("Uploading your content..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data = {"caption": caption}
                    response = requests.post("http://localhost:8000/upload", files=files, data=data, headers=get_headers())

                    if response.status_code == 200:
                        st.success("Post shared successfully!")
                        st.rerun()
                    else:
                        st.error("Upload failed. Please try again.")


def encode_text_for_overlay(text):
    if not text:
        return ""
    base64_text = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    return urllib.parse.quote(base64_text)


def create_transformed_url(original_url, transformation_params, caption=None):
    if caption:
        encoded_caption = encode_text_for_overlay(caption)
        text_overlay = f"l-text,ie-{encoded_caption},ly-N20,lx-20,fs-100,co-white,bg-000000A0,l-end"
        transformation_params = text_overlay

    if not transformation_params:
        return original_url

    parts = original_url.split("/")

    imagekit_id = parts[3]
    file_path = "/".join(parts[4:])
    base_url = "/".join(parts[:4])
    return f"{base_url}/tr:{transformation_params}/{file_path}"


def feed_page():
    st.markdown("<h2 style='color: #1f1f1f; margin-bottom: 1.5rem;'>Feed</h2>", unsafe_allow_html=True)

    response = requests.get("http://localhost:8000/feed", headers=get_headers())
    if response.status_code == 200:
        posts = response.json()["posts"]

        if not posts:
            st.info("No posts yet. Be the first to share something!")
            return

        col1, col2, col3 = st.columns([1, 3, 1])
        
        with col2:
            for post in posts:
                with st.container():
                    st.markdown("<div class='post-card'>", unsafe_allow_html=True)
                    
                    header_col1, header_col2 = st.columns([5, 1])
                    with header_col1:
                        st.markdown(f"<span class='user-email'>{post['email']}</span>", unsafe_allow_html=True)
                        st.markdown(f"<span class='post-date'>{post['created_at'][:10]}</span>", unsafe_allow_html=True)
                    with header_col2:
                        if post.get('is_owner', False):
                            if st.button("Delete", key=f"delete_{post['id']}", type="secondary"):
                                del_response = requests.delete(f"http://localhost:8000/posts/{post['id']}", headers=get_headers())
                                if del_response.status_code == 200:
                                    st.success("Post deleted")
                                    st.rerun()
                                else:
                                    st.error("Failed to delete")

                    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
                    
                    caption = post.get('caption', '')
                    if caption:
                        st.markdown(f"<p style='color: #374151; margin-bottom: 1rem;'>{caption}</p>", unsafe_allow_html=True)
                    
                    if post['file_type'] == 'image':
                        uniform_url = create_transformed_url(post['url'], "", None)
                        st.image(uniform_url, use_container_width=True)
                    else:
                        uniform_video_url = create_transformed_url(post['url'], "w-600,h-400,cm-pad_resize,bg-blurred", None)
                        st.video(uniform_video_url)

                    st.markdown("</div>", unsafe_allow_html=True)
                    st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)
    else:
        st.error("Failed to load feed")


if st.session_state.user is None:
    login_page()
else:
    st.sidebar.markdown(f"<h3 style='color: #1f1f1f;'>Hello, {st.session_state.user['email'].split('@')[0]}</h3>", unsafe_allow_html=True)
    st.sidebar.markdown("<p style='color: #6b7280; font-size: 0.875rem;'>Welcome back!</p>", unsafe_allow_html=True)

    if st.sidebar.button("Logout", use_container_width=True, type="secondary"):
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigation", ["Feed", "Upload"], label_visibility="collapsed")

    if page == "Feed":
        feed_page()
    else:
        upload_page()