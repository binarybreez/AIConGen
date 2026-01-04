# AI Video Generation API

A FastAPI-based backend service that transforms simple user prompts into rich, multi-scene video content with AI-generated audio and subtitles.

## Overview

This service enhances user input into detailed video generation prompts, breaking down content into multiple scenes with distinct descriptions and characters. It orchestrates video generation through Replicate's AI models and adds professional audio with subtitles via ElevenLabs.

## Features

- **Prompt Enhancement**: Transforms simple prompts into detailed, scene-by-scene video descriptions using Google Gemini
- **Multi-Scene Generation**: Automatically breaks down content into different scenes with unique character descriptions
- **AI Audio Generation**: Generates high-quality voiceovers with subtitles using ElevenLabs API
- **Video Generation**: Creates videos using Replicate's AI models
- **Stock Footage Integration**: Supports Pexels API for stock video content
- **RESTful API**: Clean, well-documented API endpoints with automatic OpenAPI documentation

## Tech Stack

- **Framework**: FastAPI
- **AI Services**: Google Gemini API, Replicate, ElevenLabs
- **Media**: Pexels API
- **Containerization**: Docker, Docker Compose
- **Python**: 3.x

## Prerequisites

- Python 3.8+
- Docker and Docker Compose
- API Keys for:
  - Google Gemini
  - ElevenLabs
  - Replicate
  - Pexels

## Installation

### Clone the Repository

```bash
git clone https://github.com/binarybreez/AIConGen.git
cd AICongen
```

### Environment Configuration

Create a `.env` file in the root directory with the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key
XI_API_KEY=your_elevenlabs_api_key
REPLICATE_API_TOKEN=your_replicate_token
PEXEL_KEY=your_pexels_api_key
```

## Running the Application

### Option 1: Using Docker Compose (Recommended)

```bash
# To build 
docker-compose up --build

# To run
docker-compose up 
```

### Option 2: Direct Python Execution

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Status

🚧 **In Development**

Core features (prompt enhancement, scene generation, audio/video integration) are complete and functional. Additional features and optimizations are planned for future releases.

## Roadmap

- [ ] Additional video generation models
- [ ] Batch processing support
- [ ] Custom voice options
- [ ] Video editing capabilities
- [ ] Progress tracking for long-running tasks


## Contact

- **Email** : datavista.tech@gmail.com
- **Github**: https://github.com/binarybreez
