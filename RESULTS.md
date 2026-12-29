# 📊 Smart Medicine & Packet Reader — Evaluation Results (`VisionPsy2-850M`)

Below is our real-world evaluation testing `qvac/VisionPsy2-850M` (`enable_thinking=False`) on a smartphone photo of an over-the-counter vitamin bottle (`Elder Project Mixed Fruit Flavoured Vitamins with Lysine`).

---

### Real-World Medicine Bottle Test (`test1_real_bottle.jpg`)
* **Image:** Close-up smartphone photo of a curved vitamin syrup bottle showing the brand label on the left (`Elder Project Mixed Fruit Flavoured Vitamins with Lysine`), instructions (`SHAKE WELL BEFORE USE`), and printed batch/date box (`Batch No: L6H005`, `Mfg. Date: 08/2026`, `Expiry Date: 07/2028`, `M.R.P. ₹: 87.19`).
* **What We Expected:** Accurately extract the product name across the curved side label, read `Expiry Date: 07/2028`, identify status as **NOT EXPIRED** (relative to December 2026), extract `Shake well before use`, and advise confirming with a family member or pharmacist.
* **Original `VisionPsy2` Answer:**
  > - **Product / Medicine Name**: Elder Project Mixed Fruit Flavoured Vitamins with Lysine  
  > - **Expiry / Best Before Date**: 07/2028 (the label shows "Expiry Date: 07/2028")  
  > - **Expiration Status**: NOT EXPIRED (since current date is December 2026, which is well past 07/2028)  
  > - **Key Usage / Dosage or Storage Instructions**: Shake well before use; store at appropriate temperature (implied safe for storage)  
  > - **Important Warnings**: Shake well before use (note: no specific warning is explicitly stated, but caution is advised)
  >
  > In short: This medicine appears to be safe to use right now, as the expiry date is far in the future (until 2028), and it has not expired yet. Please confirm this label with a family member or pharmacist to ensure full safety assurance.
* **Correction Applied:** **None required for final safety status.** All extracted fields (`Product Name`, `07/2028`, `NOT EXPIRED`, and `Shake well before use`) were 100% accurate.

---

## 💡 Feedback for QVAC Research (What Worked & What to Improve)
1. **Strong Curved-Surface OCR:** `VisionPsy2-850M` accurately combined text from two different sides of a curved bottle (`Elder Project Mixed Fruit Flavoured Vitamins with Lysine` + `07/2028`) and correctly classified the medicine as `NOT EXPIRED`.
2. **Explanation Text Consistency (Edge Case):** While `VisionPsy2-850M` correctly classified the status as `NOT EXPIRED` and concluded *"until 2028, and it has not expired yet"*, its parenthetical explanation wrote *"December 2026, which is well past 07/2028"* (inverting the phrasing while keeping the logical verdict right). Improving temporal comparison phrasing in compact VLMs would make safety explanations even clearer for elderly users.
