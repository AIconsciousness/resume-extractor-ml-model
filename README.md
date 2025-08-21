# 🚀 Resume Extractor - AI Powered Resume Analysis

A powerful AI-driven resume parsing and skills extraction tool built with FastAPI, spaCy, and modern web technologies.

## ✨ Features

- **📄 Multi-Format Support**: PDF, DOCX, TXT files
- **🤖 AI-Powered Extraction**: Advanced NLP using spaCy
- **🎨 Beautiful UI**: Modern, responsive web interface
- **📊 Dual View Modes**: Table and Card view for results
- **🔄 Real-time Processing**: Live file upload and analysis
- **📱 Mobile Responsive**: Works on all devices

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **ML/NLP**: spaCy, YAKE, RapidFuzz
- **File Processing**: PyMuPDF, pdfminer.six, docx2txt
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Styling**: Modern CSS with gradients and animations

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/AIconsciousness/resume-extractor-ml-model.git
   cd resume-extractor-ml-model
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   ```bash
   # Windows
   .\venv\Scripts\Activate.ps1
   
   # Linux/Mac
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Download spaCy model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

6. **Run the application**
   ```bash
   python api.py
   ```

7. **Open in browser**
   ```
   http://localhost:8000
   ```

## 📁 Project Structure

```
resume-extractor/
├── api.py              # FastAPI server with endpoints
├── extractor.py        # Core ML extraction logic
├── parsers.py          # File parsing utilities
├── skills_vocab.json   # Skills vocabulary database
├── index.html          # Beautiful web interface
├── requirements.txt    # Python dependencies
└── README.md          # Project documentation
```

## 🔧 API Endpoints

### `GET /`
- Serves the main HTML interface
- Beautiful resume upload and analysis UI

### `POST /extract`
- **Input**: Resume file (PDF, DOCX, TXT)
- **Output**: Extracted information in JSON format
- **Features**: Name, email, phone, skills, education, experience, languages, certifications

## 🎯 Usage

1. **Upload Resume**: Drag & drop or click to upload
2. **Processing**: AI analyzes the document in real-time
3. **View Results**: Choose between table or card view
4. **Export**: Results displayed in organized format

## 🎨 UI Features

- **Gradient Design**: Modern purple-blue gradient theme
- **Drag & Drop**: Intuitive file upload interface
- **Loading Animation**: Smooth processing indicators
- **Responsive Layout**: Works on desktop and mobile
- **Interactive Elements**: Hover effects and smooth transitions

## 🔍 Extraction Capabilities

- **Personal Info**: Name, email, phone number
- **Skills**: Technical and soft skills identification
- **Education**: Academic background and qualifications
- **Experience**: Work history and job details
- **Languages**: Language proficiency detection
- **Certifications**: Professional certifications

## 🚀 Deployment

### Local Development
```bash
python api.py
```

### Production Deployment
```bash
# Using uvicorn directly
uvicorn api:app --host 0.0.0.0 --port 8000

# Using gunicorn (Linux/Mac)
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker
```

## 📊 Performance

- **File Size**: Supports up to 50MB files
- **Processing Time**: Typically 2-5 seconds per resume
- **Accuracy**: High precision skills extraction
- **Scalability**: FastAPI async processing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- **spaCy**: Advanced NLP capabilities
- **FastAPI**: High-performance web framework
- **PyMuPDF**: PDF processing
- **YAKE**: Keyword extraction

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Check the documentation
- Review the code examples

---

**Made with ❤️ by AIconsciousness**

*Transform your resume analysis workflow with AI-powered insights!*
