"""
INSTALLATION & SETUP GUIDE
==========================

Step-by-step guide to install and run the Hybrid Document Detector
"""

# ================================================================
# STEP 1: Install Python Dependencies
# ================================================================

# From the project root directory:
# cd c:\Users\dell\OneDrive\Desktop\cllg project\Deepfakedetection2

# Install document detector requirements:
# pip install torch transformers numpy scipy scikit-learn nltk PyPDF2 tqdm

# Or install from requirements.txt:
# pip install -r backend2/document_detector/requirements.txt


# ================================================================
# STEP 2: Verify Installation
# ================================================================

# Test imports:
# python -c "import torch; import transformers; print('✓ Dependencies installed')"


# ================================================================
# STEP 3: Test the Detector
# ================================================================

"""
Test that the detector initializes and models load correctly.
First run will download ~1.2GB of pretrained models.
"""

from backend2.custom_document_model import DocumentDetectionModel

# Initialize (downloads models on first run)
print("Initializing detector...")
model = DocumentDetectionModel()
print("✓ Detector ready!")

# Test with sample text
sample_text = """
Artificial intelligence represents a transformative technology that has the potential 
to revolutionize numerous industries. Furthermore, it is important to note that the 
applications of AI are becoming increasingly prevalent in modern society. In conclusion, 
the significance of this technology cannot be overstated, and its role in shaping the 
future remains paramount.
"""

result = model.analyze_text(sample_text, return_details=True)
print("\nAnalysis Result:")
print(f"Label: {result['label']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Fake Probability: {result['fake_probability']:.2%}")


# ================================================================
# STEP 4: Integration with Flask Backend
# ================================================================

"""
Add these routes to your main.py Flask app:
"""

# --------- Example Flask Integration ---------

# from flask import request, jsonify
# from backend2.custom_document_model import DocumentDetectionModel
# 
# # Initialize once at startup
# doc_model = DocumentDetectionModel()
# 
# @app.route('/api/document/analyze', methods=['POST'])
# def analyze_document():
#     """Analyze uploaded document"""
#     if 'file' not in request.files:
#         return jsonify({"error": "No file provided"}), 400
#     
#     file = request.files['file']
#     if file.filename == '':
#         return jsonify({"error": "No file selected"}), 400
#     
#     # Save temporary file
#     import tempfile
#     import os
#     with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
#         file.save(tmp.name)
#         tmp_path = tmp.name
#     
#     try:
#         # Analyze document
#         result = doc_model.predict(tmp_path, return_details=True)
#         return jsonify(result)
#     finally:
#         # Clean up
#         try:
#             os.remove(tmp_path)
#         except:
#             pass
#
#
# @app.route('/api/document/analyze-text', methods=['POST'])
# def analyze_text():
#     """Analyze text directly"""
#     data = request.get_json()
#     if 'text' not in data:
#         return jsonify({"error": "No text provided"}), 400
#     
#     result = doc_model.analyze_text(data['text'], return_details=True)
#     return jsonify(result)


# ================================================================
# STEP 5: Frontend Integration (React)
# ================================================================

"""
Example React component to call the backend:
"""

# --------- Example React Code ---------

# const DocumentAnalyzer = () => {
#   const [result, setResult] = useState(null);
#   const [loading, setLoading] = useState(false);
#
#   const analyzeFile = async (file) => {
#     setLoading(true);
#     const formData = new FormData();
#     formData.append('file', file);
#
#     try {
#       const response = await fetch('/api/document/analyze', {
#         method: 'POST',
#         body: formData
#       });
#       const data = await response.json();
#       setResult(data);
#     } finally {
#       setLoading(false);
#     }
#   };
#
#   const analyzeText = async (text) => {
#     setLoading(true);
#     try {
#       const response = await fetch('/api/document/analyze-text', {
#         method: 'POST',
#         headers: { 'Content-Type': 'application/json' },
#         body: JSON.stringify({ text })
#       });
#       const data = await response.json();
#       setResult(data);
#     } finally {
#       setLoading(false);
#     }
#   };
#
#   return (
#     <div>
#       {loading && <p>Analyzing...</p>}
#       {result && (
#         <div>
#           <h3>{result.label}</h3>
#           <p>Confidence: {(result.confidence * 100).toFixed(1)}%</p>
#           <p>AI Probability: {(result.fake_probability * 100).toFixed(1)}%</p>
#         </div>
#       )}
#     </div>
#   );
# };


# ================================================================
# STEP 6: Troubleshooting
# ================================================================

"""
Common issues and solutions:
"""

# Issue 1: "ModuleNotFoundError: No module named 'transformers'"
# Solution: pip install transformers

# Issue 2: Model download fails
# Solution: Download manually:
#   python -c "from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('roberta-base-openai-detector')"

# Issue 3: CUDA out of memory
# Solution: Use CPU (slower but works):
#   In detector.py, change: device = "cpu"

# Issue 4: Very slow on first run
# Solution: Model downloading. Be patient, first run takes 2-3 minutes.

# Issue 5: Results seem wrong
# Solution: Models improve with text length. Minimum 50 characters required.
#           Thresholds changed from old model - adjust if needed.


# ================================================================
# STEP 7: Performance Tuning
# ================================================================

"""
Optional optimizations:
"""

# For CPU-only systems, use lighter models:
# - distilroberta-base (faster, slightly less accurate)
# - distilgpt2 (already using this)

# For faster inference, disable return_details:
# result = model.predict(file_path, return_details=False)

# For batch analysis:
# for file in files:
#     result = model.predict(file)
#     print(result['label'])

# For streaming responses:
# Stream analysis progress for large files by chunking analysis


# ================================================================
# STEP 8: Monitor and Logging
# ================================================================

"""
The detector logs analysis progress:
"""

# - Shows when models load
# - Indicates which analyzers are available
# - Logs errors during analysis
# - Can adjust log level in utils/logger.py

# To enable debug logging:
# from document_detector.utils.logger import get_logger
# logger = get_logger(__name__, level=logging.DEBUG)


# ================================================================
# STEP 9: Model Management
# ================================================================

"""
Pretrained models are cached in:
~/.cache/huggingface/hub/

To free up space:
rm -rf ~/.cache/huggingface/  # This will require re-downloading

To use different model:
In detector.py, change:
  TransformerAnalyzer(model_name="your-model-name")
  PerplexityAnalyzer(model_name="your-gpt-model")
"""

# ================================================================
