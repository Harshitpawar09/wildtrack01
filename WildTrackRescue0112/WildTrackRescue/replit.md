# WildTrack - Animal Footprint Identification System

## Overview
WildTrack is a web application that identifies animal species from footprint images using AI-powered image analysis. Built with Python/Flask backend and HTML/Tailwind CSS frontend, it provides real-time species identification with confidence scores and detailed species information.

## Project Structure
```
.
├── app.py                          # Flask backend with image analysis logic
├── requirements.txt                # Python dependencies
├── templates/                      # Flask templates
│   ├── base.html                  # Base template with navigation
│   ├── home.html                  # Landing page with species statistics
│   ├── upload.html                # Image upload and analysis interface
│   ├── about.html                 # About page
│   └── contact.html               # Contact form
├── static/                        # Static assets
│   ├── css/                       # CSS files
│   ├── js/                        # JavaScript files
│   └── images/                    # Static images
├── models/                        # AI models and datasets
│   └── footprints_dataset/        # Animal footprint images
│       ├── _teaser.png           # Reference image for analysis
│       ├── deer_*.jpg            # Deer footprint samples
│       ├── bear_*.jpg            # Bear footprint samples
│       ├── wolf_*.jpg            # Wolf footprint samples
│       ├── tiger_*.jpg           # Tiger footprint samples
│       ├── dog_*.jpg             # Dog paw print samples
│       └── elephant_*.jpg        # Elephant footprint samples
└── attached_assets/               # Downloaded stock images
    └── stock_images/              # Source footprint images
```

## Features
1. **Home Page**: Hero section with "How It Works" process, Popular Species grid, Most Identified Species statistics
2. **Upload & Analysis**: Real-time image upload with drag-and-drop, AI-powered footprint analysis, confidence scoring
3. **Species Database**: Comprehensive database with 5+ animal species including deer, bear, tiger, wolf, and dog
4. **Image Processing**: Advanced preprocessing with grayscale conversion, contrast enhancement, Gaussian filtering, and feature extraction
5. **Results Display**: Species name, scientific name, confidence percentage, habitat, diet, and conservation status

## Technologies
- **Backend**: Python 3.11, Flask 3.1.2
- **Image Processing**: Pillow 11.3.0, NumPy 2.3.3, SciPy 1.16.2
- **Frontend**: HTML5, Tailwind CSS (CDN), Vanilla JavaScript
- **Analysis**: Feature extraction (intensity, edges, area), image comparison algorithms

## Animal Species Supported
- White-tailed Deer (Odocoileus virginianus)
- American Black Bear (Ursus americanus)
- Bengal Tiger (Panthera tigris tigris)
- Gray Wolf (Canis lupus)
- Domestic Dog (Canis lupus familiaris)
- African Elephant (available in dataset)

## Image Analysis Pipeline
1. **Upload**: User uploads footprint image
2. **Preprocessing**: Convert to grayscale, enhance contrast, resize to standard size
3. **Feature Extraction**: Calculate intensity, standard deviation, edge features, and area
4. **Classification**: Rule-based classification using extracted features
5. **Confidence Calculation**: Compare features with reference images to determine confidence score
6. **Results**: Return species information with confidence percentage

## Running the Application
The Flask server runs on `0.0.0.0:5000` with debug mode enabled. The workflow is configured to start automatically with `python app.py`.

Access the application at: http://localhost:5000

## Recent Changes (October 11, 2025)
- Fixed Flask folder structure (moved HTML files to templates/)
- Downloaded animal footprint dataset with 17+ images across 6 species
- Updated requirements.txt with correct dependencies (Pillow, numpy, scipy)
- Fixed app.py to bind to 0.0.0.0:5000 for Replit environment
- Added SESSION_SECRET environment variable support
- Created models/footprints_dataset/ with reference images
- Configured Flask workflow to run on port 5000
- Successfully tested home page and upload functionality

## Development Notes
- Dataset includes stock images of animal footprints in mud/sand
- Reference image (_teaser.png) used for image comparison
- Image analysis uses scipy for Gaussian filtering and feature extraction
- Classification logic based on edge intensity, area, and contrast features
- All templates use Tailwind CSS for responsive design

## API Endpoints
- `GET /` - Home page
- `GET /upload` - Upload page
- `GET /about` - About page
- `GET /contact` - Contact page
- `POST /api/analyze` - Analyze uploaded footprint image (returns JSON)
- `POST /api/contact` - Submit contact form (returns JSON)

## Environment Variables
- `SESSION_SECRET` - Flask session secret key (optional, defaults to 'wildtrack-secret-key')
