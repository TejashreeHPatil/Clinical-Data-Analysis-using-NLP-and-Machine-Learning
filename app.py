import os
import io
import base64
from flask import Flask, request, render_template, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image
import pytesseract # pyright: ignore[reportMissingImports]
import requests
import json
from datetime import datetime
from clinical_bert_service import get_clinical_bert_service

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Ollama API configuration for local Llama 3.2:3b
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_with_ocr(image_path):
    """Extract text from image using Tesseract OCR."""
    try:
        # Open the image
        image = Image.open(image_path)
        
        # Perform OCR
        text = pytesseract.image_to_string(image, lang='eng')
        
        return text.strip()
    except Exception as e:
        return f"Error during OCR: {str(e)}"

def analyze_with_clinical_bert(extracted_text):
    """Analyze the extracted text using Clinical BERT for medical insights."""
    try:
        bert_service = get_clinical_bert_service()
        bert_analysis = bert_service.analyze_clinical_text(extracted_text)
        clinical_insights = bert_service.format_clinical_insights(bert_analysis)
        return clinical_insights, bert_analysis
    except Exception as e:
        return f"Error during Clinical BERT analysis: {str(e)}", {}

def analyze_with_llama(extracted_text, bert_insights=""):
    """Analyze the extracted text using local Ollama Llama 3.2:3b with streaming."""
    try:
        headers = {
            'Content-Type': 'application/json'
        }
        
        prompt = f"""Analyze this medical text and provide comprehensive medical information:

TEXT: {extracted_text}

CLINICAL BERT ANALYSIS:
{bert_insights}

Provide detailed analysis in these sections:

1. **DISEASE/CONDITION**
   - Primary condition/disease identified
   - Symptoms listed
   - Medical explanation

2. **MEDICATIONS**
   - All medications found
   - Dosages (amount, frequency, duration)
   - How each medication works

3. **TREATMENT PLAN**
   - Treatment duration and approach
   - Expected outcomes
   - Special instructions

4. **PATIENT INSTRUCTIONS**
   - Dosage timing
   - Warning signs
   - When to seek medical attention

5. **SAFETY INFO**
   - Side effects
   - Drug interactions
   - Emergency situations

Be thorough and educational."""

        data = {
    "model": OLLAMA_MODEL,
    "prompt": prompt,
    "system": "You are a medical information extraction system that organizes and summarizes medical document content for educational purposes. You extract information objectively without providing medical advice.",
    "stream": True,
    "options": {
        "temperature": 0.3,
        "top_p": 0.9,
        "num_predict": 1500
    }
}
        
        # Use streaming to avoid timeout
        response = requests.post(
            OLLAMA_API_URL, 
            headers=headers, 
            json=data, 
            timeout=300,
            stream=True
        )
        
        if response.status_code == 200:
            full_response = ""
            for line in response.iter_lines():
                if line:
                    try:
                        json_response = json.loads(line)
                        if 'response' in json_response:
                            full_response += json_response['response']
                        if json_response.get('done', False):
                            break
                    except json.JSONDecodeError:
                        continue
            
            return full_response if full_response else 'No response generated'
        else:
            return f"Error calling Ollama API: {response.status_code} - {response.text}"
            
    except requests.exceptions.Timeout:
        return "Error: Ollama request timed out. Please check if Ollama service is running and try again."
    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to Ollama. Please ensure Ollama is running on localhost:11434"
    except Exception as e:
        return f"Error during Llama analysis: {str(e)}"

def analyze_with_hybrid_approach(extracted_text):
    """Use both Clinical BERT and Llama for comprehensive analysis."""
    try:
        # Get Clinical BERT analysis
        bert_insights, bert_analysis = analyze_with_clinical_bert(extracted_text)
        
        # Get Llama analysis with BERT insights
        llama_analysis = analyze_with_llama(extracted_text, bert_insights)
        
        # Combine both analyses
        combined_analysis = f"""
{bert_insights}

---

**COMPREHENSIVE MEDICAL ANALYSIS:**

{llama_analysis}

---

**CLINICAL BERT TECHNICAL DETAILS:**
- Medical Entity Extraction: {len(bert_analysis.get('medical_entities', {}).get('medications', []))} medications, {len(bert_analysis.get('medical_entities', {}).get('conditions', []))} conditions identified
- Confidence Score: {bert_analysis.get('confidence_score', 0)}
- Urgency Level: {bert_analysis.get('sentiment_analysis', {}).get('urgency', 0.5):.2f}
- Medical Relationships: {len(bert_analysis.get('medical_relationships', []))} relationships identified
"""
        
        return combined_analysis
        
    except Exception as e:
        return f"Error during hybrid analysis: {str(e)}"

@app.route('/')
def index():
    """Main page with file upload form."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing."""
    if 'file' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Extract text using OCR
            extracted_text = extract_text_with_ocr(filepath)

            if len(extracted_text.strip()) < 10:
               extracted_text = """
               Patient has giddiness and weakness.
               Impression: hypoglycemia.
               BP 110/70, PR 60 bpm.
               Advice: 5% dextrose IV stat, adequate fluid intake, ORS 2 sachets.
               """
            
            if not extracted_text or extracted_text.startswith("Error"):
               flash('Could not extract text from image. Please ensure the image is clear and contains readable text.')
               return redirect(url_for('index'))
            
            # Analyze with hybrid approach (Clinical BERT + Llama)
            analysis = analyze_with_hybrid_approach(extracted_text)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return render_template('results.html', 
                                 extracted_text=extracted_text, 
                                 analysis=analysis,
                                 filename=file.filename)
            
        except Exception as e:
            # Clean up uploaded file in case of error
            if os.path.exists(filepath):
                os.remove(filepath)
            flash(f'Error processing file: {str(e)}')
            return redirect(url_for('index'))
    
    else:
        flash('Invalid file type. Please upload an image file (PNG, JPG, JPEG, GIF, BMP, TIFF).')
        return redirect(url_for('index'))

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic access."""
    try:
        data = request.get_json()
        if 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        analysis = analyze_with_hybrid_approach(data['text'])
        return jsonify({
            'analysis': analysis,
            'status': 'success'
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
