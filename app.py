import streamlit as st
from search_engine import search_images
from index_images import index_images_from_folder
from PIL import Image
import tempfile
import os
import base64
from io import BytesIO

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI Photo Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
    /* ===== Import Google Font ===== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ===== Global Styles ===== */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ===== Hide default Streamlit elements ===== */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ===== Sidebar Styling ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a3e 50%, #24243e 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #c0c0d0 !important;
    }

    /* ===== Hero Section ===== */
    .hero-container {
        text-align: center;
        padding: 2rem 1rem 1.5rem 1rem;
        margin-bottom: 1rem;
    }

    .hero-icon {
        font-size: 3.5rem;
        margin-bottom: 0.5rem;
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }

    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.4rem;
        letter-spacing: -0.5px;
    }

    .hero-subtitle {
        font-size: 1.05rem;
        color: #8888aa;
        font-weight: 400;
        letter-spacing: 0.3px;
    }

    /* ===== Glass Card ===== */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(12px);
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }

    .glass-card:hover {
        border-color: rgba(102, 126, 234, 0.25);
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.08);
    }

    .card-header {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin-bottom: 1rem;
    }

    .card-icon {
        font-size: 1.5rem;
        width: 42px;
        height: 42px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 12px;
        background: linear-gradient(135deg, rgba(102,126,234,0.15), rgba(118,75,162,0.15));
    }

    .card-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #e0e0f0;
        margin: 0;
    }

    .card-desc {
        font-size: 0.85rem;
        color: #7a7a9a;
        margin: 0;
    }

    /* ===== Step Badge ===== */
    .step-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        font-size: 0.7rem;
        font-weight: 700;
        padding: 0.25rem 0.7rem;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 1rem;
    }

    /* ===== Best Match Card ===== */
    .best-match-wrapper {
        background: linear-gradient(135deg, rgba(102,126,234,0.08), rgba(240,147,251,0.06));
        border: 1px solid rgba(102, 126, 234, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }

    .best-match-wrapper::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
    }

    .best-match-label {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.3rem 0.9rem;
        border-radius: 20px;
        letter-spacing: 0.5px;
        margin-bottom: 1rem;
    }

    /* ===== Score Badge ===== */
    .score-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        background: rgba(102, 126, 234, 0.12);
        color: #a0b0ff;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.3rem 0.75rem;
        border-radius: 10px;
        margin-top: 0.5rem;
        border: 1px solid rgba(102, 126, 234, 0.15);
    }

    /* ===== Gallery Image Card ===== */
    .img-card {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        overflow: hidden;
        transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
    }

    .img-card:hover {
        transform: translateY(-4px);
        border-color: rgba(102,126,234,0.3);
        box-shadow: 0 12px 40px rgba(0,0,0,0.25);
    }

    .img-card img {
        width: 100%;
        border-radius: 14px 14px 0 0;
    }

    .img-card-body {
        padding: 0.9rem 1rem;
    }

    .img-card-name {
        font-size: 0.82rem;
        color: #c0c0d8;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* ===== Section Divider ===== */
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(102,126,234,0.2), transparent);
        margin: 1.5rem 0;
        border: none;
    }

    /* ===== Results Header ===== */
    .results-header {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 1.2rem;
    }

    .results-header-text {
        font-size: 1.2rem;
        font-weight: 700;
        color: #e0e0f0;
    }

    .results-count {
        background: rgba(102, 126, 234, 0.12);
        color: #a0b0ff;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.2rem 0.6rem;
        border-radius: 8px;
    }

    /* ===== Empty State ===== */
    .empty-state {
        text-align: center;
        padding: 3rem 1rem;
        color: #7a7a9a;
    }

    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 0.8rem;
        opacity: 0.5;
    }

    .empty-state-text {
        font-size: 1rem;
        font-weight: 500;
    }

    /* ===== Button Styling ===== */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.3px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.45) !important;
    }

    /* ===== Text Input ===== */
    .stTextInput > div > div > input {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        color: #e0e0f0 !important;
        padding: 0.7rem 1rem !important;
        font-size: 0.95rem !important;
        transition: border-color 0.3s ease !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: rgba(102, 126, 234, 0.5) !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.15) !important;
    }

    /* ===== File Uploader ===== */
    .stFileUploader {
        border-radius: 14px !important;
    }

    .stFileUploader > div {
        background: rgba(255,255,255,0.02) !important;
        border: 2px dashed rgba(102, 126, 234, 0.25) !important;
        border-radius: 14px !important;
        transition: border-color 0.3s ease !important;
    }

    .stFileUploader > div:hover {
        border-color: rgba(102, 126, 234, 0.5) !important;
    }

    /* ===== Slider ===== */
    .stSlider > div > div > div > div {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
    }

    /* ===== Stat Pill ===== */
    .stat-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        background: rgba(102, 126, 234, 0.08);
        border: 1px solid rgba(102, 126, 234, 0.12);
        padding: 0.4rem 0.85rem;
        border-radius: 10px;
        font-size: 0.8rem;
        color: #a0b0ff;
        font-weight: 500;
    }

    /* ===== Fade In Animation ===== */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .fade-in {
        animation: fadeInUp 0.6s ease forwards;
    }

    /* ===== Spinner Overrides ===== */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Helper: image to base64
# -----------------------------
def image_to_base64(img, max_size=600):
    """Convert a PIL image to base64 string for embedding in HTML."""
    img.thumbnail((max_size, max_size), Image.LANCZOS)
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode()


# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1.5rem 0 1rem 0;">
        <div style="font-size: 2.2rem; margin-bottom: 0.3rem;">🔍</div>
        <div style="font-size: 1.3rem; font-weight: 700; 
                    background: linear-gradient(135deg, #667eea, #f093fb);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text;">PhotoSearch AI</div>
        <div style="font-size: 0.75rem; color: #6a6a8a; margin-top: 0.3rem;">
            Powered by CLIP + FAISS
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    st.markdown("##### ⚙️ Settings")
    top_k = st.slider("Number of results", min_value=2, max_value=12, value=6, step=1)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    st.markdown("##### 📖 How it works")
    st.markdown("""
    <div style="font-size: 0.82rem; line-height: 1.7; color: #8888aa;">
        <b style="color:#a0b0ff;">1.</b> Upload your images or enter a folder path<br>
        <b style="color:#a0b0ff;">2.</b> Click <b>Index</b> to generate AI embeddings<br>
        <b style="color:#a0b0ff;">3.</b> Search using natural language queries<br>
        <b style="color:#a0b0ff;">4.</b> Get results ranked by visual similarity
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size: 0.75rem; color: #5a5a7a; text-align: center; padding-top: 0.5rem;">
        Built with ❤️ using Streamlit<br>
        OpenCLIP · FAISS · PyTorch
    </div>
    """, unsafe_allow_html=True)


# -----------------------------
# Hero Section
# -----------------------------
st.markdown("""
<div class="hero-container fade-in">
    <div class="hero-icon">📸</div>
    <div class="hero-title">AI Photo Search</div>
    <div class="hero-subtitle">Search your images using natural language — powered by OpenAI CLIP</div>
</div>
""", unsafe_allow_html=True)


# =============================
# STEP 1: INDEX IMAGES
# =============================
st.markdown("""
<div class="glass-card fade-in">
    <div class="step-badge">Step 1</div>
    <div class="card-header">
        <div class="card-icon">📂</div>
        <div>
            <p class="card-title">Index Your Images</p>
            <p class="card-desc">Upload images or provide a folder path to build the search index</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

tab_upload, tab_folder = st.tabs(["☁️ Upload Images", "📁 Local Folder Path"])

with tab_upload:
    uploaded_files = st.file_uploader(
        "Drag and drop your images here",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:
        st.markdown(
            f'<div class="stat-pill">📎 {len(uploaded_files)} images selected</div>',
            unsafe_allow_html=True,
        )

    if st.button("🚀 Index Uploaded Images", key="btn_upload", use_container_width=True):
        if uploaded_files:
            with st.spinner("Indexing images... this may take a moment"):
                # Save uploaded files to a temp folder and index
                with tempfile.TemporaryDirectory() as tmp_dir:
                    for uf in uploaded_files:
                        file_path = os.path.join(tmp_dir, uf.name)
                        with open(file_path, "wb") as f:
                            f.write(uf.getbuffer())
                    result = index_images_from_folder(tmp_dir)
            st.success(f"✅ {result}")
        else:
            st.warning("Please upload at least one image first.")

with tab_folder:
    folder_path = st.text_input(
        "Enter the full path to your image folder:",
        placeholder=r"C:\Users\YourName\Pictures",
        label_visibility="collapsed",
    )

    if st.button("🚀 Index Folder", key="btn_folder", use_container_width=True):
        if folder_path:
            with st.spinner("Indexing images... this may take a moment"):
                result = index_images_from_folder(folder_path)
            st.success(f"✅ {result}")
        else:
            st.warning("Please enter a valid folder path.")


# =============================
# STEP 2: SEARCH
# =============================
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

st.markdown("""
<div class="glass-card fade-in">
    <div class="step-badge">Step 2</div>
    <div class="card-header">
        <div class="card-icon">🔍</div>
        <div>
            <p class="card-title">Search Your Images</p>
            <p class="card-desc">Describe what you're looking for in plain English</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

col_search, col_btn = st.columns([4, 1])

with col_search:
    query = st.text_input(
        "Search query",
        placeholder='Try: "a sunset over mountains" or "people smiling"',
        label_visibility="collapsed",
    )

with col_btn:
    search_clicked = st.button("🔎 Search", key="btn_search", use_container_width=True)


# =============================
# RESULTS
# =============================
if search_clicked:
    if query:
        try:
            with st.spinner("Searching..."):
                results = search_images(query, top_k=top_k)

            if results:
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

                # ---- Best Match ----
                best_path, best_score = results[0]

                try:
                    best_img = Image.open(best_path)
                    best_b64 = image_to_base64(best_img, max_size=800)
                    best_name = os.path.basename(best_path)

                    st.markdown(f"""
                    <div class="best-match-wrapper fade-in">
                        <div class="best-match-label">⭐ Best Match</div>
                        <div style="display: flex; gap: 1.5rem; align-items: flex-start; flex-wrap: wrap;">
                            <div style="flex: 1; min-width: 280px;">
                                <img src="data:image/jpeg;base64,{best_b64}" 
                                     style="width: 100%; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.3);" />
                            </div>
                            <div style="flex: 0 0 220px; padding-top: 0.5rem;">
                                <div style="font-size: 0.85rem; color: #8888aa; margin-bottom: 0.5rem;">Filename</div>
                                <div style="font-size: 1rem; color: #e0e0f0; font-weight: 600; word-break: break-all;">{best_name}</div>
                                <div style="margin-top: 1rem;">
                                    <div style="font-size: 0.85rem; color: #8888aa; margin-bottom: 0.3rem;">Similarity Score</div>
                                    <div style="font-size: 1.8rem; font-weight: 800; 
                                                background: linear-gradient(135deg, #667eea, #f093fb);
                                                -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                                                background-clip: text;">{best_score:.3f}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                except Exception:
                    st.error(f"Could not load best match: {best_path}")

                # ---- Other Results ----
                if len(results) > 1:
                    other_results = results[1:]

                    st.markdown(f"""
                    <div class="results-header fade-in">
                        <span class="results-header-text">🖼️ More Results</span>
                        <span class="results-count">{len(other_results)} found</span>
                    </div>
                    """, unsafe_allow_html=True)

                    cols = st.columns(3)
                    for i, (path, score) in enumerate(other_results):
                        try:
                            img = Image.open(path)
                            img_b64 = image_to_base64(img)
                            fname = os.path.basename(path)

                            with cols[i % 3]:
                                st.markdown(f"""
                                <div class="img-card fade-in" style="animation-delay: {i * 0.1}s; margin-bottom: 1rem;">
                                    <img src="data:image/jpeg;base64,{img_b64}" />
                                    <div class="img-card-body">
                                        <div class="img-card-name" title="{fname}">{fname}</div>
                                        <div class="score-badge">📊 {score:.3f}</div>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                        except Exception:
                            with cols[i % 3]:
                                st.caption(f"Could not load: {path}")
            else:
                st.markdown("""
                <div class="empty-state fade-in">
                    <div class="empty-state-icon">🔎</div>
                    <div class="empty-state-text">No matching images found</div>
                    <div style="font-size: 0.85rem; color: #6a6a8a; margin-top: 0.5rem;">
                        Try a different search term or index more images
                    </div>
                </div>
                """, unsafe_allow_html=True)

        except Exception:
            st.markdown("""
            <div class="empty-state fade-in">
                <div class="empty-state-icon">📂</div>
                <div class="empty-state-text">No index found</div>
                <div style="font-size: 0.85rem; color: #6a6a8a; margin-top: 0.5rem;">
                    Please index a folder of images first (Step 1) before searching
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("Please enter a search query.")