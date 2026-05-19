from io import BytesIO

from flask import Flask, jsonify, request, send_from_directory
from PIL import Image
import torch
from transformers import CLIPModel, CLIPProcessor

app = Flask(__name__, static_folder=".", static_url_path="")

MODEL_NAME = "openai/clip-vit-base-patch32"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME).to(DEVICE)
model.eval()

CANDIDATES = [
    {
        "bikeName": "Yamaha R7",
        "bikeDesc": "Perfil deportivo, energia intensa y presencia agresiva.",
        "bikeImage": "/assets/r7.jpg",
        "prompt": "a person with a sporty, aggressive, high-energy style, like a supersport motorcycle rider",
    },
    {
        "bikeName": "BMW GS 1250",
        "bikeDesc": "Vibra aventurera, exploradora y lista para rutas largas.",
        "bikeImage": "/assets/bmw.jpg",
        "prompt": "an adventurous person, outdoorsy, explorer vibe, like an adventure motorcycle rider",
    },
    {
        "bikeName": "Royal Enfield Classic 350",
        "bikeDesc": "Estilo clasico, relajado y con personalidad vintage.",
        "bikeImage": "/assets/royalenfield.jpg",
        "prompt": "a classic, retro, elegant, calm style, like a vintage motorcycle enthusiast",
    },
    {
        "bikeName": "Honda PCX 160",
        "bikeDesc": "Enfoque urbano, practico y comodo para el dia a dia.",
        "bikeImage": "/assets/pcx.jpg",
        "prompt": "an urban, practical, minimalist, daily commuting style, like a scooter rider",
    },
    {
        "bikeName": "Ducati Scrambler",
        "bikeDesc": "Actitud creativa, libre y moderna con toque rebelde.",
        "bikeImage": "/assets/scrambler.jpg",
        "prompt": "a creative, modern, rebellious lifestyle, stylish casual look, like a scrambler rider",
    },
]


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/analyze", methods=["POST"])
def analyze_image():
    if "image" not in request.files:
        return jsonify({"error": "No se envio ninguna imagen."}), 400

    image_file = request.files["image"]
    if image_file.filename == "":
        return jsonify({"error": "Archivo de imagen invalido."}), 400

    try:
        image = Image.open(BytesIO(image_file.read())).convert("RGB")
        best, confidence = classify_bike_style(image)
        return jsonify(
            {
                "bikeName": best["bikeName"],
                "bikeDesc": best["bikeDesc"],
                "bikeImage": best["bikeImage"],
                "confidence": round(confidence * 100, 1),
            }
        )
    except Exception as e:
        return jsonify({"error": f"Error al analizar imagen localmente: {str(e)}"}), 500


def classify_bike_style(image):
    prompts = [item["prompt"] for item in CANDIDATES]

    inputs = processor(text=prompts, images=image, return_tensors="pt", padding=True)
    inputs = {k: v.to(DEVICE) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        image_embeds = outputs.image_embeds
        text_embeds = outputs.text_embeds

        image_embeds = image_embeds / image_embeds.norm(dim=-1, keepdim=True)
        text_embeds = text_embeds / text_embeds.norm(dim=-1, keepdim=True)

        scores = (image_embeds @ text_embeds.T).squeeze(0)
        probs = torch.softmax(scores, dim=0)
        best_index = int(torch.argmax(probs).item())
        confidence = float(probs[best_index].item())

    return CANDIDATES[best_index], confidence


if __name__ == "__main__":
    app.run(debug=True, port=5000)
