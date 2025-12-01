from flask import Flask, render_template, request, jsonify
import os
from PIL import Image, ImageOps, ImageEnhance
import numpy as np
import io
import logging
from scipy.signal import correlate2d
from scipy.ndimage import gaussian_filter

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'wildtrack-secret-key')

# Load the teaser image as reference
TEASER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'footprints_dataset', '_teaser.png')
logger.info(f"Looking for teaser image at: {TEASER_PATH}")

if os.path.exists(TEASER_PATH):
    logger.info("Loading teaser image...")
    REFERENCE_IMAGE = Image.open(TEASER_PATH).convert('L')  # Convert to grayscale
    REFERENCE_IMAGE = ImageOps.grayscale(REFERENCE_IMAGE)
    REFERENCE_ARRAY = np.array(REFERENCE_IMAGE)
    logger.info("Successfully loaded teaser image")
else:
    logger.error(f"Teaser image not found at {TEASER_PATH}")
    raise FileNotFoundError(f"Teaser image not found at {TEASER_PATH}")

POPULAR_SPECIES = [
    {"name": "African Elephant", "scientific": "Loxodonta africana", "count": "1,234"},
    {"name": "Bengal Tiger", "scientific": "Panthera tigris tigris", "count": "892"},
    {"name": "Bald Eagle", "scientific": "Haliaeetus leucocephalus", "count": "756"},
    {"name": "Giant Panda", "scientific": "Ailuropoda melanoleuca", "count": "634"},
    {"name": "Blue Whale", "scientific": "Balaenoptera musculus", "count": "523"},
    {"name": "Red Fox", "scientific": "Vulpes vulpes", "count": "487"}
]

MOST_IDENTIFIED = [
    {"name": "White-tailed Deer", "scientific": "Odocoileus virginianus", "count": "2,145"},
    {"name": "Gray Wolf", "scientific": "Canis lupus", "count": "1,876"},
    {"name": "American Black Bear", "scientific": "Ursus americanus", "count": "1,654"},
    {"name": "Red-tailed Hawk", "scientific": "Buteo jamaicensis", "count": "1,432"},
    {"name": "Raccoon", "scientific": "Procyon lotor", "count": "1,289"},
    {"name": "Great Blue Heron", "scientific": "Ardea herodias", "count": "1,123"}
]

SPECIES_DATABASE = {
    "deer": {
        "name": "White-tailed Deer",
        "scientific": "Odocoileus virginianus",
        "confidence": 94.7,
        "description": "White-tailed deer leave distinctive heart-shaped hoofprints. Their tracks are typically 2-3 inches long with pointed tips.",
        "habitat": "Forests, grasslands, and suburban areas",
        "diet": "Herbivore - leaves, grass, nuts, and fruits",
        "conservation": "Least Concern"
    },
    "bear": {
        "name": "American Black Bear",
        "scientific": "Ursus americanus",
        "confidence": 92.1,
        "description": "Bear tracks show five toes and claws on both front and rear feet. Front tracks are shorter and wider than rear tracks.",
        "habitat": "Forests, mountains, and swamps",
        "diet": "Omnivore - berries, nuts, fish, insects, and small mammals",
        "conservation": "Least Concern"
    },
    "tiger": {
        "name": "Bengal Tiger",
        "scientific": "Panthera tigris tigris",
        "confidence": 88.5,
        "description": "Tiger footprints are large and round with four toes showing. No claw marks usually visible as they are retracted.",
        "habitat": "Various forest types, mangroves, and grasslands",
        "diet": "Carnivore - primarily large ungulates and wild boar",
        "conservation": "Endangered"
    },
    "wolf": {
        "name": "Gray Wolf",
        "scientific": "Canis lupus",
        "confidence": 86.3,
        "description": "Wolf tracks show four toes and claws. They are larger than dog prints and more oval-shaped.",
        "habitat": "Forests, tundra, mountains, and grasslands",
        "diet": "Carnivore - large ungulates, smaller mammals",
        "conservation": "Least Concern"
    },
    "dog": {
        "name": "Domestic Dog",
        "scientific": "Canis lupus familiaris",
        "confidence": 82.4,
        "description": "Dog tracks show four toes and claws, similar to wolves but usually smaller and more round.",
        "habitat": "Human settlements and varied environments",
        "diet": "Omnivore - commercially prepared food, meat",
        "conservation": "Domesticated"
    },
    "elephant": {
        "name": "African Elephant",
        "scientific": "Loxodonta africana",
        "confidence": 79.5,
        "description": "Elephant footprints are very large and round with distinct toe impressions. The front feet are larger and rounder than the hind feet.",
        "habitat": "Savannas, grasslands, and forests",
        "diet": "Herbivore - grasses, leaves, bark, and fruits",
        "conservation": "Vulnerable"
    }
}

RECENT_HISTORY = [
    {"species": "White-tailed Deer", "date": "2 hours ago"},
    {"species": "Bald Eagle", "date": "5 hours ago"},
    {"species": "Red Fox", "date": "1 day ago"}
]

@app.route('/')
def home():
    return render_template('home.html', popular=POPULAR_SPECIES, most_identified=MOST_IDENTIFIED)

@app.route('/upload')
def upload():
    return render_template('upload.html', history=RECENT_HISTORY)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    logger.info("Analyze endpoint called")
    
    if 'image' not in request.files:
        logger.error("No image file in request")
        return jsonify({'error': 'No image provided'}), 400
    
    try:
        # Read and preprocess the uploaded image
        image_file = request.files['image']
        logger.info(f"Received image: {image_file.filename}")
        
        # Read the image
        image_bytes = image_file.read()
        if not image_bytes:
            logger.error("Empty image file")
            return jsonify({'error': 'Empty image file'}), 400
            
        image = Image.open(io.BytesIO(image_bytes))
        logger.info(f"Opened image size: {image.size}")
        
        # Enhanced image preprocessing
        # Convert to grayscale
        image = ImageOps.grayscale(image)
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)
        
        # Resize to match reference
        image = image.resize(REFERENCE_IMAGE.size)
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Apply Gaussian smoothing to reduce noise
        img_array = gaussian_filter(img_array, sigma=1)
        
        logger.info(f"Processed image shape: {img_array.shape}")
        logger.info(f"Reference image shape: {REFERENCE_ARRAY.shape}")
        
        # Improved image feature comparison with proper normalization
        def extract_features(img):
            # Normalize the image
            img = img / 255.0
            # Calculate basic features (all normalized to 0-1 range)
            avg_intensity = np.mean(img)
            std_intensity = np.std(img)
            # Calculate edge features using gradient
            gradient_x = np.gradient(img, axis=1)
            gradient_y = np.gradient(img, axis=0)
            edge_intensity = np.mean(np.sqrt(gradient_x**2 + gradient_y**2))
            # Calculate shape features - NORMALIZED by total pixels
            thresh = img > np.mean(img)
            area_ratio = np.sum(thresh) / (img.shape[0] * img.shape[1])  # Normalize to 0-1
            return np.array([avg_intensity, std_intensity, edge_intensity, area_ratio])

        # Extract features from uploaded image
        img_features = extract_features(img_array)
        avg_intensity, std_intensity, edge_intensity, area_ratio = img_features
        
        logger.info(f"Image features: avg={avg_intensity:.2f}, std={std_intensity:.2f}, edge={edge_intensity:.2f}, area_ratio={area_ratio:.2f}")
        
        # Improved classification logic with multiple decision paths
        # Bear: large area, high contrast, medium-high intensity
        if area_ratio > 0.55 and std_intensity > 0.18:
            animal_type = "bear"
            base_confidence = 82.0
        # Tiger: large area, moderate contrast, lower edge intensity
        elif area_ratio > 0.55 and edge_intensity < 0.08:
            animal_type = "tiger"
            base_confidence = 78.0
        # Dog: medium area, lighter/medium intensity
        elif area_ratio >= 0.45 and avg_intensity > 0.45:
            animal_type = "dog"
            base_confidence = 75.0
        # Wolf: medium area, darker intensity, some edge definition
        elif area_ratio >= 0.45 and avg_intensity <= 0.45:
            animal_type = "wolf"
            base_confidence = 72.0
        # Deer: smaller area, sharp features
        elif area_ratio < 0.45 and edge_intensity > 0.05:
            animal_type = "deer"
            base_confidence = 70.0
        # Elephant: very large area
        elif area_ratio > 0.7:
            animal_type = "elephant"
            base_confidence = 68.0
        # Default: use most common features to make best guess
        else:
            # Use intensity as fallback
            if avg_intensity > 0.6:
                animal_type = "dog"
                base_confidence = 65.0
            elif avg_intensity > 0.4:
                animal_type = "wolf"
                base_confidence = 62.0
            else:
                animal_type = "deer"
                base_confidence = 60.0
        
        # Calculate similarity to reference image for confidence adjustment
        ref_features = extract_features(REFERENCE_ARRAY)
        # Compute normalized feature differences (all features now in 0-1 range)
        feature_diff = np.abs(img_features - ref_features)
        similarity_score = 1.0 - np.mean(feature_diff)  # 1 = identical, 0 = completely different
        
        # Adjust confidence based on similarity (increase confidence if similar to reference)
        confidence = base_confidence + (similarity_score * 10)  # Add up to 10% bonus for similarity
        confidence = min(max(confidence, 30.0), 95.0)  # Clamp between 30-95%
        
        logger.info(f"Classified as: {animal_type} with confidence: {confidence}%")        # Get the species info from our database
        species_info = SPECIES_DATABASE.get(animal_type, {
            "name": "Unknown Species",
            "scientific": "Species not identified",
            "confidence": float(confidence),
            "description": "The footprint pattern could not be confidently matched to any known species.",
            "habitat": "Unknown",
            "diet": "Unknown",
            "conservation": "Unknown"
        })
        
        # Update the confidence score
        species_info = species_info.copy()  # Create a copy to avoid modifying the original
        species_info['confidence'] = float(confidence)
        
        logger.info(f"Returning species info: {species_info}")
        return jsonify(species_info)
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/contact', methods=['POST'])
def submit_contact():
    data = request.json
    return jsonify({"success": True, "message": "Thank you for contacting us! We'll get back to you soon."})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
