import streamlit as st
from search_engine import search_images
from index_images import index_images_from_folder
from PIL import Image

st.set_page_config(page_title="AI Photo Search", layout="wide")

st.title("📸 AI-Powered Photo Search")
st.write("Search your own image folder using natural language")

# -----------------------------
# Folder indexing section
# -----------------------------
st.subheader("📂 Step 1: Enter Folder Path")

folder_path = st.text_input(
    "Enter the full path of the folder containing your images:",
    placeholder=r"C:\Users\YourName\Pictures"
)

if st.button("Index Images"):
    if folder_path:
        with st.spinner("Indexing images... please wait"):
            result = index_images_from_folder(folder_path)
        st.success(result)
    else:
        st.warning("Please enter a valid folder path.")

st.divider()

# -----------------------------
# Search section
# -----------------------------
st.subheader("🔍 Step 2: Search Images")

query = st.text_input("Enter your search query:")

if st.button("Search"):
    if query:
        try:
            results = search_images(query, top_k=6)

            if results:
                # -----------------------------
                # Best Match
                # -----------------------------
                best_path, best_score = results[0]

                st.subheader("⭐ Best Match")

                try:
                    best_img = Image.open(best_path)
                    st.image(
                        best_img,
                        caption=f"{best_path}\nScore: {best_score:.3f}",
                        use_container_width=True
                    )
                except Exception:
                    st.write(f"Could not load best match image: {best_path}")

                st.divider()

                # -----------------------------
                # Other Matches
                # -----------------------------
                if len(results) > 1:
                    st.subheader("🖼️ Other Matches")
                    cols = st.columns(3)

                    for i, (path, score) in enumerate(results[1:]):
                        try:
                            img = Image.open(path)

                            with cols[i % 3]:
                                st.image(
                                    img,
                                    caption=f"{path}\nScore: {score:.3f}",
                                    use_container_width=True
                                )

                        except Exception:
                            st.write(f"Could not load image: {path}")
            else:
                st.info("No matching images found.")

        except Exception:
            st.error("Please index a folder first before searching.")
    else:
        st.warning("Please enter a search query.")