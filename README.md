## 💊 Smart Medicine & Packet Reader (Powered by QVAC VisionPsy2)

**Track 01 · Everyday Apps** | Built for the **VisionPsy Hackathon: Build Agents That See**

## 🎯 Who It Helps & What It Solves
Elderly people and busy family members often struggle to read tiny, curved, or low-contrast expiry dates and usage instructions on medicine bottles and packets. **Smart Medicine & Packet Reader** uses **QVAC VisionPsy2-850M** to extract key label details into large, easy-to-read cards, verify expiration dates against today's date, and encourage confirming medical details with a family member or pharmacist.

---

## 🚀 Zero-Setup Localhost Execution (`python app.py`)
Running `app.py` **automatically checks and installs any missing Python packages** (`flask`, `torch`, `torchvision`, `transformers`, `accelerate`, `pillow`), applies image contrast/sharpness enhancement for real smartphone photos, loads `qvac/VisionPsy2-850M`, and launches a local web server with click-to-upload and drag-and-drop image scanning:

Once loaded, open **`http://127.0.0.1:5000`** in your browser to upload any label photo.
*(Tip: On lower-RAM CPU machines, run `VISIONPSY_MODEL=qvac/VisionPsy2-490M python app.py`.)*

---

## 🛠️ How VisionPsy2 Is Used
1. **Strict Prompt Ordering:** Passes the uploaded label image **before** the text prompt with `enable_thinking=False` as specified in QVAC documentation.
2. **Smartphone Image Enhancement:** Uses `PIL.ImageOps.autocontrast` and `PIL.ImageEnhance.Sharpness` before inference so real-world indoor photos are easier to read.
3. **Date-Aware Safety & Human-in-the-Loop:** Injects the current system date (`datetime.now()`) into the prompt to check expiration status (`NOT EXPIRED`, `EXPIRED`, or `UNKNOWN`), reminds users to confirm medical labels with a family member or pharmacist, and includes a **Human Verification / Correction** box.

---

