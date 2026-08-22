# 🎨 AI Style Studio

AI Style Studio is an AI-powered image styling application that lets you transform images using artistic references and neural style transfer.

I built this project to explore how modern image-generation models and classical neural style transfer can work together in one application.

The project has two different approaches to image styling:

* **Neural Style Transfer** using VGG19
* **AI Reference-Based Styling** using Stable Diffusion v1.5 and IP-Adapter

The frontend provides a simple interface for uploading images and interacting with the styling system, while the backend handles the actual AI processing.

## 🚀 Live Demo

**Frontend:**
https://ai-style-studio-hazel.vercel.app

> The frontend is publicly deployed on Vercel. The AI processing backend currently runs locally because the image-generation models require significantly more compute than a free backend hosting service provides.

## ✨ Features

### 🖼️ Reference-Based AI Styling

Upload a content image and a reference image, then use the reference image to influence the visual style of the generated result.

The backend uses:

* Stable Diffusion v1.5
* IP-Adapter
* Hugging Face Diffusers
* PyTorch

You can control parameters such as:

* Prompt
* Negative prompt
* Style strength
* Generation strength
* Guidance scale
* Number of inference steps
* Random seed

### 🎨 Neural Style Transfer

The project also includes a classical neural style-transfer pipeline based on **VGG19**.

It extracts content and style features from the images and optimizes the generated image using:

* Content loss
* Style loss
* Total variation loss

The implementation also includes gradient clipping and early stopping.

### ⚡ FastAPI Backend

The AI processing system is exposed through a FastAPI backend.

The API includes endpoints for:

* Health checking
* Neural style transfer
* AI reference-based image generation

### 🌐 Modern Frontend

The frontend is built with React and Vite and provides the user interface for the application.

The frontend is deployed on Vercel.

## 🧠 How It Works

The project follows this general flow:

```text
User
 │
 ▼
React + Vite Frontend
 │
 ▼
FastAPI Backend
 │
 ├───────────────┐
 ▼               ▼
Neural Style     Stable Diffusion
Transfer         + IP-Adapter
 │               │
 ▼               ▼
VGG19            Reference-based
                 image generation
 │               │
 └───────┬───────┘
         ▼
   Generated Image
```

### Neural Style Transfer

The classical pipeline uses VGG19 to extract visual features from the content and style images.

The generated image is then optimized so that it preserves the content of the original image while matching the visual characteristics of the style image.

### AI Reference Styling

The modern pipeline uses Stable Diffusion v1.5 with IP-Adapter.

The content image provides the base composition while the reference image influences the visual style.

## 🛠️ Tech Stack

### Frontend

* React
* Vite
* JavaScript
* CSS

### Backend

* Python
* FastAPI
* Uvicorn

### AI / Machine Learning

* PyTorch
* Torchvision
* Diffusers
* Transformers
* Stable Diffusion v1.5
* IP-Adapter
* VGG19

### Other

* Hugging Face
* Git
* GitHub
* Vercel

## 📁 Project Structure

```text
AI-image-Genration/
│
├── backend/
│   ├── ai_engine/
│   │   ├── __init__.py
│   │   └── pipeline.py
│   │
│   ├── assets/
│   │   ├── content/
│   │   └── styles/
│   │
│   ├── nst/
│   │   ├── engine.py
│   │   ├── features.py
│   │   ├── losses.py
│   │   └── preprocessing.py
│   │
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
└── .gitignore
```

## ⚙️ Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/mrutyunjaya-Dash/AI-Style-Studio.git
cd AI-Style-Studio
```

### 2. Set up the backend

Create and activate a Python virtual environment inside the backend directory.

```bash
cd backend
python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

### 3. Run the frontend

Open another terminal and move into the frontend directory:

```bash
cd frontend
```

Install the dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will normally be available at:

```text
http://localhost:5173
```

## 💻 Hardware Note

The AI generation pipeline is computationally expensive.

The application automatically detects whether CUDA is available and uses the GPU when possible. Otherwise, it falls back to CPU.

For local development, a CUDA-capable NVIDIA GPU is recommended for significantly better generation performance.

Running Stable Diffusion and neural style transfer entirely on CPU can be considerably slower.

## 🔒 Git & Project Hygiene

The repository intentionally ignores files that should not be committed, including:

* Python virtual environments
* Node modules
* Environment variables
* Generated output files
* Python cache files
* Local IDE configuration

This keeps the repository focused on the actual source code.

## 📌 What I Learned

Building AI Style Studio helped me understand more than just how to call an image-generation model.

Some of the main things I worked with were:

* Building an AI application around real image-generation pipelines
* Working with Stable Diffusion and IP-Adapter
* Implementing neural style transfer with VGG19
* Designing FastAPI endpoints for AI workloads
* Handling image uploads and generated files
* Managing GPU/CPU execution with PyTorch
* Connecting a React frontend with a Python backend
* Using Git and GitHub for version control
* Deploying a React application with Vercel

## 🔮 Future Improvements

Some things I would like to explore in future versions:

* Better cloud GPU deployment
* Faster image generation
* User authentication
* Image history and galleries
* More style controls
* Additional image-generation models
* Better production storage for generated images
* Improved error handling and monitoring

## 👨‍💻 Author

**Mrutyunjaya Dash**

Built as a personal AI/ML project to learn, experiment, and build something real with modern generative AI.

---

⭐ If you find the project interesting, feel free to explore the code and experiment with it.
