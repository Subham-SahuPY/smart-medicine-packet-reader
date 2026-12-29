"""
Smart Medicine & Packet Reader (Powered by QVAC VisionPsy2)
Track 01: Everyday Apps | VisionPsy Hackathon

HOW THIS FILE WORKS:
1. Automatically checks and installs required Python packages (flask, torch, transformers, accelerate, pillow)
   so judges do not have to manually run pip install commands.
2. Loads QVAC VisionPsy2 (defaults to 850M; override with VISIONPSY_MODEL=qvac/VisionPsy2-490M for lighter CPUs).
3. Starts a clean, elderly-friendly localhost web server at http://127.0.0.1:5000 supporting both
   click-to-upload and drag-and-drop image scanning.
"""

import os
import sys
import subprocess
import importlib.util

# ---------------------------------------------------------------------------
# STEP 1: Automatic Dependency Installer (Zero manual setup for judges)
# ---------------------------------------------------------------------------
REQUIRED_PACKAGES = {
    "flask": "flask",
    "PIL": "pillow",
    "torch": "torch",
    "torchvision": "torchvision",
    "transformers": "transformers>=5.0.0",
    "accelerate": "accelerate",
}


def ensure_dependencies():
    missing = []
    for import_name, pip_name in REQUIRED_PACKAGES.items():
        if importlib.util.find_spec(import_name) is None:
            missing.append(pip_name)

    if missing:
        print(f"Installing missing packages automatically: {', '.join(missing)} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", *missing])
        print("All dependencies installed successfully!\n")
    else:
        print("All required Python packages are already installed.\n")

ensure_dependencies()

from datetime import datetime
from flask import Flask, render_template_string, request, jsonify
from PIL import Image
import torch
from transformers import AutoModelForImageTextToText, AutoProcessor

# ---------------------------------------------------------------------------
# STEP 2: Load QVAC VisionPsy2 Model
# ---------------------------------------------------------------------------
MODEL_ID = os.environ.get("VISIONPSY_MODEL", "qvac/VisionPsy2-850M")

print("=" * 72)
print("Smart Medicine & Packet Reader — Starting Localhost Server")
print("=" * 72)

print(f"\nLoading {MODEL_ID}... (First run downloads model weights)")
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.bfloat16 if device == "cuda" else torch.float32

processor = AutoProcessor.from_pretrained(MODEL_ID)
model = AutoModelForImageTextToText.from_pretrained(
    MODEL_ID,
    dtype=dtype,
    device_map="auto" if device == "cuda" else None,
)
if device == "cpu":
    model = model.to("cpu")

print(f"{MODEL_ID} loaded successfully on {device.upper()}!")

app = Flask(__name__)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Smart Medicine & Packet Reader</title>
  <style>
    :root {
      --bg: #f4f7fb; --card: #ffffff; --primary: #0f62fe; --primary-hover: #0353e9;
      --text: #161616; --muted: #525252; --border: #dde3ec;
      --safe-bg: #defbe6; --safe-text: #0e6027;
      --warn-bg: #fff1f1; --warn-text: #a2191f;
      --unk-bg: #fcf4d6; --unk-text: #684e00;
    }
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { background: var(--bg); color: var(--text); margin: 0; padding: 24px; }
    .container { max-width: 1040px; margin: 0 auto; }
    header {
      background: linear-gradient(135deg, #0f62fe 0%, #002d9c 100%);
      color: white; padding: 24px 32px; border-radius: 16px;
      box-shadow: 0 8px 24px rgba(15, 98, 254, 0.18); margin-bottom: 24px;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
    }
    header h1 { margin: 0; font-size: 1.75rem; }
    header p { margin: 6px 0 0; opacity: 0.9; font-size: 1rem; }
    .badge-model { background: rgba(255,255,255,0.18); padding: 8px 14px; border-radius: 999px; font-size: 0.85rem; font-weight: 600; }
    .grid { display: grid; grid-template-columns: 1fr 1.15fr; gap: 24px; }
    @media (max-width: 820px) { .grid { grid-template-columns: 1fr; } }
    .card {
      background: var(--card); border-radius: 16px; padding: 24px;
      border: 1px solid var(--border); box-shadow: 0 4px 14px rgba(0,0,0,0.04);
    }
    .card h2 { margin-top: 0; font-size: 1.2rem; color: #002d9c; }
    .drop-zone {
      border: 2px dashed #8da8d6; border-radius: 12px; padding: 26px;
      text-align: center; cursor: pointer; background: #f8fbff; transition: 0.2s; user-select: none;
    }
    .drop-zone:hover, .drop-zone.drag-over {
      background: #e5f0ff; border-color: var(--primary); transform: scale(1.01);
    }
    #previewImg { max-width: 100%; max-height: 220px; border-radius: 10px; margin-top: 12px; display: none; }
    label { display: block; font-weight: 600; margin: 16px 0 6px; font-size: 0.95rem; }
    select, input[type="text"], textarea {
      width: 100%; padding: 12px; border-radius: 10px; border: 1px solid #c6c6c6;
      font-size: 1rem; background: #fff;
    }
    button.primary-btn {
      width: 100%; margin-top: 20px; padding: 14px; border: none; border-radius: 12px;
      background: var(--primary); color: white; font-size: 1.05rem; font-weight: 700; cursor: pointer;
    }
    button.primary-btn:hover { background: var(--primary-hover); }
    button.primary-btn:disabled { background: #8d8d8d; cursor: not-allowed; }
    .status-pill {
      display: inline-block; padding: 8px 16px; border-radius: 999px;
      font-weight: 700; font-size: 0.95rem; margin-bottom: 14px;
    }
    .status-safe { background: var(--safe-bg); color: var(--safe-text); }
    .status-expired { background: var(--warn-bg); color: var(--warn-text); }
    .status-unknown { background: var(--unk-bg); color: var(--unk-text); }
    .output-box {
      background: #f8fafc; border: 1px solid var(--border); border-radius: 12px;
      padding: 16px; white-space: pre-wrap; line-height: 1.6; font-size: 1.02rem;
    }
    .human-note {
      margin-top: 16px; padding: 14px; border-radius: 12px;
      background: #eef4ff; border-left: 4px solid var(--primary); font-size: 0.95rem;
    }
    .correction-box { margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--border); }
    .save-fix-btn {
      margin-top: 10px; padding: 10px 16px; border-radius: 10px; border: 1px solid var(--primary);
      background: white; color: var(--primary); font-weight: 700; cursor: pointer;
    }
  </style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>💊 Smart Medicine & Packet Reader</h1>
      <p>Large-Text Label Assistant for Elderly Care & Families</p>
    </div>
    <div class="badge-model">⚡ {{ model_id }} · {{ today }}</div>
  </header>

  <div class="grid">
    <div class="card">
      <h2>1. Scan Medicine or Food Label</h2>
      <div class="drop-zone" id="dropZone" onclick="document.getElementById('fileInput').click()">
        <strong>📸 Click Here to Upload OR Drag & Drop a Photo</strong><br>
        <span id="fileNameText" style="color:#525252; font-size:0.9rem;">Supports medicine strips, bottles, or food packets (PNG/JPG)</span>
        <input type="file" id="fileInput" accept="image/*" style="display:none" onchange="handleFileSelect(this.files[0])" />
        <div style="display:flex; justify-content:center;">
          <img id="previewImg" alt="Uploaded label preview" />
        </div>
      </div>

      <label for="itemType">2. Item Category</label>
      <select id="itemType">
        <option value="Medicine Strip / Bottle">Medicine Strip / Bottle</option>
        <option value="Food Packet / Box">Food Packet / Box</option>
        <option value="Household Product Label">Household Product Label</option>
      </select>

      <label for="question">3. Question to Ask</label>
      <input type="text" id="question" value="Is this safe to use right now? List name, expiry date, and instructions clearly." />

      <button class="primary-btn" id="analyzeBtn" onclick="analyzeImage()">🔍 Read & Verify Label</button>
    </div>

    <div class="card">
      <h2>2. Easy-to-Read Safety Summary</h2>
      <div id="statusBadge" class="status-pill status-unknown">Waiting for label photo...</div>
      <div id="resultBox" class="output-box">Click or drag a clear or blurry label photo on the left, then click "Read & Verify Label".</div>

      <div class="human-note">
        🤝 <strong>Family & Pharmacist Check:</strong> AI is a helpful second pair of eyes, but confirming medicine labels and expiry dates with a family member or pharmacist is always a great habit.
      </div>

      <div class="correction-box">
        <label for="correctionInput">✏️ Human Verification / Correction (If Label Was Blurry or Misread)</label>
        <textarea id="correctionInput" rows="2" placeholder="Type verified expiry date or correction here..."></textarea>
        <button class="save-fix-btn" onclick="applyCorrection()">✅ Apply Human Verification</button>
      </div>
    </div>
  </div>
</div>

<script>
  let selectedFile = null;
  const dropZone = document.getElementById('dropZone');

  ['dragenter', 'dragover'].forEach(eventName => {
    dropZone.addEventListener(eventName, e => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.add('drag-over');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, e => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.remove('drag-over');
    });
  });

  dropZone.addEventListener('drop', e => {
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      handleFileSelect(files[0]);
    }
  });

  function handleFileSelect(file) {
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      alert("Please select a valid image file (PNG, JPG, WEBP).");
      return;
    }
    selectedFile = file;
    document.getElementById('fileNameText').innerText = "Selected: " + file.name;

    const reader = new FileReader();
    reader.onload = e => {
      const img = document.getElementById('previewImg');
      img.src = e.target.result;
      img.style.display = 'block';
    };
    reader.readAsDataURL(file);
  }

  async function analyzeImage() {
    if (!selectedFile) {
      alert("Please click or drag-and-drop a label image first!");
      return;
    }
    const btn = document.getElementById('analyzeBtn');
    const resultBox = document.getElementById('resultBox');
    const badge = document.getElementById('statusBadge');

    btn.disabled = true;
    btn.innerText = "VisionPsy2 is reading the label...";
    resultBox.innerText = "Analyzing image details and checking expiration date...";

    const formData = new FormData();
    formData.append("image", selectedFile);
    formData.append("item_type", document.getElementById("itemType").value);
    formData.append("question", document.getElementById("question").value);

    try {
      const res = await fetch("/analyze", { method: "POST", body: formData });
      const data = await res.json();
      resultBox.innerText = data.answer;
      badge.className = "status-pill " + data.badge_class;
      badge.innerText = data.badge_text;
    } catch (err) {
      resultBox.innerText = "Error analyzing image: " + err;
    } finally {
      btn.disabled = false;
      btn.innerText = "Read & Verify Label";
    }
  }

  function applyCorrection() {
    const fix = document.getElementById("correctionInput").value.trim();
    if (!fix) return;
    const resultBox = document.getElementById("resultBox");
    const badge = document.getElementById('statusBadge');
    badge.className = "status-pill status-safe";
    badge.innerText = "VERIFIED BY HUMAN";
    resultBox.innerText = "HUMAN-VERIFIED RESULT:\\n" + fix + "\\n\\n--- Original VisionPsy2 Output ---\\n" + resultBox.innerText;
  }
</script>
</body>
</html>
"""

@app.route("/")
def index():
    today_display = datetime.now().strftime("%B %Y")
    return render_template_string(HTML_TEMPLATE, model_id=MODEL_ID, today=today_display)

@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("image")
    if not file:
        return jsonify({"answer": "No image received.", "badge_class": "status-unknown", "badge_text": "NO IMAGE"})

    item_type = request.form.get("item_type", "Medicine Strip / Bottle")
    extra_q = request.form.get("question", "")

    image = Image.open(file.stream).convert("RGB")
    today_str = datetime.now().strftime("%B %Y (%m/%Y)")

    prompt = (
        f"You are a helpful label-reading assistant for elderly people. Today's current date is {today_str}.\n"
        f"Examine this {item_type} carefully. Colored or red text is valid if sharp—only say 'Not clearly visible' if genuinely blurred or covered by glare.\n\n"
        f"List in clear bullet points:\n"
        f"1. Product / Medicine Name\n"
        f"2. Expiry / Best Before Date\n"
        f"3. Expiration Status (Compare against {today_str}: SAFE / NOT EXPIRED, EXPIRED, or UNKNOWN)\n"
        f"4. Key Usage / Dosage or Storage Instructions\n"
        f"5. Important Warnings\n\n"
        f"End with one friendly sentence encouraging the user to confirm this label with a family member or pharmacist.\n"
        f"User question: {extra_q}"
    )

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "image": image},
                {"type": "text", "text": prompt},
            ],
        }
    ]

    inputs = processor.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt",
        enable_thinking=False,
    ).to(model.device)

    with torch.no_grad():
        generated_ids = model.generate(**inputs, max_new_tokens=360)

    trimmed_ids = [
        out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    answer = processor.batch_decode(trimmed_ids, skip_special_tokens=True)[0].strip()

    upper_ans = answer.upper()
    if "UNKNOWN" in upper_ans or "NOT CLEARLY VISIBLE" in upper_ans:
        badge_class, badge_text = "status-unknown", "UNCLEAR LABEL — PLEASE CONFIRM WITH A PERSON"
    elif "NOT EXPIRED" in upper_ans or "SAFE" in upper_ans:
        badge_class, badge_text = "status-safe", "LIKELY SAFE (CONFIRM WITH PERSON)"
    elif "EXPIRED" in upper_ans:
        badge_class, badge_text = "status-expired", "POSSIBLY EXPIRED — CHECK CAREFULLY"
    else:
        badge_class, badge_text = "status-unknown", "REVIEW DETAILS BELOW"

    return jsonify({"answer": answer, "badge_class": badge_class, "badge_text": badge_text})

if __name__ == "__main__":
    print("\n" + "=" * 72)
    print("Smart Medicine & Packet Reader is LIVE! Click the link below:")
    print("   -> http://127.0.0.1:5000")
    print("=" * 72 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
