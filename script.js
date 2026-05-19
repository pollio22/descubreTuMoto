const imageInput = document.getElementById("imageInput");
const previewWrap = document.getElementById("previewWrap");
const preview = document.getElementById("preview");
const analyzeBtn = document.getElementById("analyzeBtn");
const result = document.getElementById("result");
const bikeName = document.getElementById("bikeName");
const bikeDesc = document.getElementById("bikeDesc");
const bikeConfidence = document.getElementById("bikeConfidence");
const userResultImage = document.getElementById("userResultImage");
const bikeResultImage = document.getElementById("bikeResultImage");
const resultImages = document.querySelector(".result-images");
const bikeResultCaption = document.querySelector("figure:nth-of-type(2) figcaption");

let selectedImage = null;

imageInput.addEventListener("change", (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  selectedImage = file;
  preview.src = URL.createObjectURL(file);
  previewWrap.classList.remove("hidden");
  analyzeBtn.disabled = false;
  result.classList.add("hidden");
});

analyzeBtn.addEventListener("click", async () => {
  if (!selectedImage) return;

  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analizando...";

  const formData = new FormData();
  formData.append("image", selectedImage);

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "No se pudo analizar la imagen.");
    }

    bikeName.textContent = data.bikeName || "Moto no definida";
    bikeDesc.textContent = data.bikeDesc || "Sin descripcion";
    bikeConfidence.textContent = data.confidence ? `Confianza: ${data.confidence}%` : "";
    userResultImage.src = preview.src;
    bikeResultImage.src = data.bikeImage || "";
    bikeResultCaption.textContent = "Moto resultado";
    resultImages.classList.remove("hidden");
    result.classList.remove("hidden");
  } catch (error) {
    bikeName.textContent = "Ups, hubo un problema";
    bikeDesc.textContent =
      error.message === "Failed to fetch"
        ? "No hay conexion con el backend. Asegurate de ejecutar: python app.py"
        : error.message;
    bikeConfidence.textContent = "";
    userResultImage.src = "";
    bikeResultImage.src = "";
    resultImages.classList.add("hidden");
    result.classList.remove("hidden");
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Descubrir mi moto";
  }
});

bikeResultImage.addEventListener("error", () => {
  bikeResultImage.src = "";
  bikeResultCaption.textContent = "Moto resultado (imagen no disponible)";
});
