import os
import numpy as np
import faiss
import torch
import open_clip
from PIL import Image
import pickle

# -----------------------------
# Setup CLIP
# -----------------------------
device = "cuda" if torch.cuda.is_available() else "cpu"

model, _, preprocess = open_clip.create_model_and_transforms(
    "ViT-B-32", pretrained="openai"
)
model.to(device)
model.eval()

# -----------------------------
# Config
# -----------------------------
INDEX_FOLDER = "image_index"
os.makedirs(INDEX_FOLDER, exist_ok=True)

SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def index_images_from_folder(image_folder):
    if not os.path.exists(image_folder):
        return f"Folder not found: {image_folder}"

    image_paths = [
        os.path.join(image_folder, fname)
        for fname in os.listdir(image_folder)
        if fname.lower().endswith(SUPPORTED_EXTENSIONS)
    ]

    if not image_paths:
        return "No supported images found in selected folder."

    print(f"Found {len(image_paths)} images. Generating embeddings...")

    embeddings = []
    valid_paths = []

    for path in image_paths:
        try:
            image = preprocess(Image.open(path).convert("RGB")).unsqueeze(0).to(device)

            with torch.no_grad():
                image_features = model.encode_image(image)

            image_features /= image_features.norm(dim=-1, keepdim=True)

            embeddings.append(image_features.cpu().numpy()[0])
            valid_paths.append(path)

            print(f"Processed: {path}")

        except Exception as e:
            print(f"Skipped {path}: {e}")

    if not embeddings:
        return "No valid images could be processed."

    embeddings = np.array(embeddings).astype("float32")

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, os.path.join(INDEX_FOLDER, "faiss_index.bin"))
    np.save(os.path.join(INDEX_FOLDER, "embeddings.npy"), embeddings)

    with open(os.path.join(INDEX_FOLDER, "paths.pkl"), "wb") as f:
        pickle.dump(valid_paths, f)

    return f"Indexing complete! Saved {len(valid_paths)} images."


# -----------------------------
# Optional terminal test
# -----------------------------
if __name__ == "__main__":
    folder = input("Enter folder path to index: ")
    result = index_images_from_folder(folder)
    print(result)