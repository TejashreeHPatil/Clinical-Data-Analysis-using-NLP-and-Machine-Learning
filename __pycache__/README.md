# Clinical Text Analyzer

A Flask-based web application that uses Tesseract OCR to extract text from medical images and combines Clinical BERT with local Ollama Llama 3.2:3b for advanced medical analysis of prescriptions and symptoms.

## Features

- **OCR Text Extraction**: Uses Tesseract to extract text from uploaded medical images
- **Hybrid AI Analysis**: Combines Clinical BERT for medical entity extraction with Ollama Llama 3.2:3b for comprehensive analysis
- **Clinical BERT Integration**: Advanced medical text understanding using specialized clinical language models
- **Modern Web Interface**: Beautiful, responsive UI built with Bootstrap 5
- **Comprehensive Analysis**: Identifies medications, dosages, symptoms, and medical information
- **Export Options**: Copy, print, and export analysis results
- **API Access**: RESTful API for programmatic access

## Prerequisites

Before running this application, make sure you have:

1. **Python 3.8+** installed
2. **Tesseract OCR** installed on your system
3. **Ollama** installed and running locally with Llama 3.2:3b model
4. **PyTorch** compatible system for Clinical BERT model

### Installing Tesseract OCR

#### macOS (using Homebrew):
```bash
brew install tesseract
```

#### Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

#### Windows:
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

### Installing and Setting up Ollama

1. **Install Ollama**:
   ```bash
   # macOS/Linux
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Or download from: https://ollama.ai/download
   ```

2. **Pull the Llama 3.2:3b model**:
   ```bash
   ollama pull llama3.2:3b
   ```

3. **Start Ollama service**:
   ```bash
   ollama serve
   ```

4. **Verify installation**:
   ```bash
   curl http://localhost:11434/api/tags
   ```

## Installation

1. **Clone or download this repository**
2. **Navigate to the project directory**:
   ```bash
   cd ClinicalText
   ```

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables** (optional):
   ```bash
   # Only needed if you want to customize the Ollama URL or model
   export OLLAMA_API_URL="http://localhost:11434/api/generate"
   export OLLAMA_MODEL="llama3.2:3b"
   ```
   
   Or create a `.env` file:
   ```
   OLLAMA_API_URL=http://localhost:11434/api/generate
   OLLAMA_MODEL=llama3.2:3b
   ```

6. **Make sure Ollama is running**:
   ```bash
   # In a separate terminal
   ollama serve
   ```

7. **Run the application**:
   ```bash
   python app.py
   ```

8. **Open your browser** and navigate to `http://localhost:5000`

## Usage

### Web Interface

1. **Upload an Image**: Click "Upload Medical Document" and select an image file
2. **Supported Formats**: PNG, JPG, JPEG, GIF, BMP, TIFF (max 16MB)
3. **Analysis**: The app will extract text using OCR and analyze it with AI
4. **Review Results**: View extracted text and comprehensive AI analysis
5. **Export**: Copy, print, or export results as needed

### API Usage

Send a POST request to `/api/analyze`:

```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Your medical text here"}'
```

Response:
```json
{
  "analysis": "AI analysis results...",
  "status": "success"
}
```

## Configuration

### Environment Variables

- `GROQ_API_KEY`: Your Groq API key for Llama 3.2 access
- `FLASK_ENV`: Set to `production` for production deployment

### App Configuration

You can modify the following in `app.py`:

- `UPLOAD_FOLDER`: Directory for temporary file uploads
- `MAX_CONTENT_LENGTH`: Maximum file size (default: 16MB)
- `ALLOWED_EXTENSIONS`: Supported image formats
- `OLLAMA_API_URL`: Ollama API endpoint (default: http://localhost:11434/api/generate)
- `OLLAMA_MODEL`: Ollama model to use (default: llama3.2:3b)

## File Structure

```
ClinicalText/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Upload page
│   └── results.html      # Results page
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── app.js        # JavaScript functionality
└── uploads/              # Temporary upload directory (created automatically)
```

## Deployment

### Production Deployment

For production deployment, consider using:

1. **Gunicorn** (included in requirements.txt):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Environment Variables**:
   ```bash
   export FLASK_ENV=production
   export GROQ_API_KEY=your-production-api-key
   ```

3. **Reverse Proxy**: Use Nginx or Apache as a reverse proxy
4. **SSL Certificate**: Enable HTTPS for secure data transmission

### Local Deployment

Since you're using local Ollama and Tesseract, simply run:

1. **Start Ollama** (in one terminal):
   ```bash
   ollama serve
   ```

2. **Start the Flask app** (in another terminal):
   ```bash
   python app.py
   ```

3. **Access the application**: http://localhost:5000

### Docker Deployment (Optional)

If you prefer Docker deployment, create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# Install Tesseract
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libtesseract-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Troubleshooting

### Common Issues

1. **Tesseract not found**: Ensure Tesseract is installed and in your PATH
2. **Ollama connection errors**: Make sure Ollama is running (`ollama serve`) and the model is available (`ollama list`)
3. **File upload issues**: Check file size limits and supported formats
4. **OCR accuracy**: Ensure images are clear, well-lit, and contain readable text
5. **Model not found**: Run `ollama pull llama3.2:3b` to download the model

### Debug Mode

Run with debug mode for detailed error messages:
```bash
export FLASK_DEBUG=1
python app.py
```

## Security Considerations

- **API Keys**: Never commit API keys to version control
- **File Uploads**: The app validates file types and sizes
- **Data Privacy**: Uploaded files are automatically deleted after processing
- **HTTPS**: Use HTTPS in production for secure data transmission

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This application is for informational purposes only. It should not be considered as medical advice, diagnosis, or treatment recommendation. Always consult with qualified healthcare professionals for proper medical guidance.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the GitHub issues
3. Create a new issue with detailed information
