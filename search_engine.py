import os
import pickle
import faiss
import torch
import open_clip

# -----------------------------
# Setup CLIP
# -----------------------------
device = "cuda" if torch.cuda.is_available() else "cpu"

model, _, preprocess = open_clip.create_model_and_transforms(
    "ViT-B-32", pretrained="openai"
)
tokenizer = open_clip.get_tokenizer("ViT-B-32")

model.to(device)
model.eval()

INDEX_FOLDER = "image_index"


def search_images(query, top_k=5):
    index_path = os.path.join(INDEX_FOLDER, "faiss_index.bin")
    paths_path = os.path.join(INDEX_FOLDER, "paths.pkl")

    if not os.path.exists(index_path) or not os.path.exists(paths_path):
        raise FileNotFoundError("No index found. Please index images first.")

    index = faiss.read_index(index_path)

    with open(paths_path, "rb") as f:
        image_paths = pickle.load(f)

    text_tokens = tokenizer([query]).to(device)

    with torch.no_grad():
        text_features = model.encode_text(text_tokens)

    text_features /= text_features.norm(dim=-1, keepdim=True)
    query_vector = text_features.cpu().numpy().astype("float32")

    scores, indices = index.search(query_vector, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < len(image_paths):
            results.append((image_paths[idx], float(score)))

    return results


# -----------------------------
# Optional terminal test
# -----------------------------
if __name__ == "__main__":
    while True:
        query = input("\nEnter search query (or type 'exit'): ")

        if query.lower() == "exit":
            break

        results = search_images(query)

        print("\nTop matches:")
        for path, score in results:
            print(f"{path}  |  Similarity Score: {score:.4f}")