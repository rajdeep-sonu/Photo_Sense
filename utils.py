import torch
import open_clip
from PIL import Image

# Select device
device = "cuda" if torch.cuda.is_available() else "cpu"

# Load CLIP model and image preprocess function
model, _, preprocess = open_clip.create_model_and_transforms(
    "ViT-B-32", pretrained="openai"
)

# Load tokenizer separately
tokenizer = open_clip.get_tokenizer("ViT-B-32")

model.to(device)
model.eval()


def test_clip():
    print("CLIP model loaded successfully!")

    # Sample text
    text = ["a dog", "a cat", "a person"]

    # Tokenize text properly
    text_tokens = tokenizer(text).to(device)

    with torch.no_grad():
        text_features = model.encode_text(text_tokens)

    print("Text embeddings shape:", text_features.shape)

    # Load sample image (optional test)
    try:
        image = preprocess(Image.open("sample_images/test.jpg")).unsqueeze(0).to(device)

        with torch.no_grad():
            image_features = model.encode_image(image)

        print("Image embeddings shape:", image_features.shape)

    except Exception as e:
        print("Image test skipped:", e)


if __name__ == "__main__":
    test_clip()