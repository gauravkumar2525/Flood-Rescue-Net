

from flask import Flask, render_template, request, jsonify, send_from_directory, session
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['GRPC_VERBOSITY'] = 'ERROR'
os.environ['GLOG_minloglevel'] = '2'

import keras
keras.config.enable_unsafe_deserialization()

from flask import redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, UserMixin, current_user
from flask_bcrypt import Bcrypt
from flask_mail import Mail, Message
from PIL import Image
from ultralytics import YOLO
import cv2
import numpy as np
import io
from werkzeug.utils import secure_filename
from chatbot_gemini import get_chatbot_response, initialize_gemini
from database import init_db, get_user_by_id
from auth import login_required
from login import login, signup, logout
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

custom_model = YOLO("final_yolo_model.pt")
human_model = YOLO("yolov8m.pt")

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production-12345')

app.config['MONGODB_URI'] = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/')
app.config['MONGODB_DB'] = os.environ.get('MONGODB_DB', 'floodApp')

app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', '1', 'yes']
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'faltukaam.gaurav@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'pkyi bgyu xbge dioo')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', app.config['MAIL_USERNAME'])

mail = Mail(app)

@app.route('/login', methods=['GET', 'POST'])
def login_route():
    return login()

@app.route('/signup', methods=['GET', 'POST'])
def signup_route():
    return signup()

@app.route('/logout')
def logout_route():
    print(f"[LOGOUT] Before clear - Session: {dict(session)}")
    session.clear()
    print(f"[LOGOUT] After clear - Session: {dict(session)}")
    return logout()

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('model', exist_ok=True)

from tensorflow.keras.models import load_model
modelUNet = load_model("unet_flood_segmentation.keras")

def preprocess_user_image(image_path, target_size=(256, 256)):
    img = Image.open(image_path).convert("RGB")
    img = img.resize(target_size)
    img_array = np.array(img)
    return img_array, img


ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/check-auth')
def check_auth():
    user_id = session.get('user_id')
    username = session.get('username')
    is_authenticated = 'user_id' in session and user_id is not None
    
    print(f"[CHECK-AUTH] Session: {dict(session)}")
    print(f"[CHECK-AUTH] user_id: {user_id}, username: {username}, authenticated: {is_authenticated}")
    
    if is_authenticated:
        return jsonify({
            'authenticated': True, 
            'username': username or 'User'
        })
    return jsonify({
        'authenticated': False,
        'username': None
    })

@app.route('/flood-detection')
@login_required
def flood_detection():
    return render_template('flood_detection.html')

@app.route('/human-detection')
@login_required
def human_detection():
    return render_template('human_detection.html')

@app.route('/chatbot')
@login_required
def chatbot_page():
    return render_template('chatbot.html')

@app.route('/chatbot', methods=['POST'])
def chatbot_api():
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'success': False, 'error': 'No message provided'}), 400
        
        user_message = (data.get('message') or '').strip()
        
        if not user_message:
            return jsonify({'success': False, 'error': 'Message cannot be empty'}), 400
        
        api_key = os.environ.get('GEMINI_API_KEY', 'AIzaSyDQeMyG4lBDIw0GmaF_VpBHEDpGC8McZZY')
        response, error = get_chatbot_response(user_message, api_key=api_key)
        
        if error:
            if "quota exceeded" in error.lower() or "rate limit" in error.lower():
                return jsonify({
                    'success': False, 
                    'error': 'API quota exceeded. Please try again later.'
                }), 429
            elif "GEMINI_API_KEY" in error or "authentication" in error.lower():
                return jsonify({
                    'success': False, 
                    'error': 'Chatbot service is temporarily unavailable.'
                }), 500
            return jsonify({'success': False, 'error': error}), 500
        
        if not response:
            return jsonify({
                'success': False, 
                'error': 'No response generated. Please try again.'
            }), 500
        
        return jsonify({'success': True, 'response': response})
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'Server error: {str(e)}'}), 500


@app.route("/flood-upload", methods=["POST"])
@login_required
def flood_upload():
    if "image" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"success": False, "error": "No image selected"}), 400

    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(upload_path)

    # Load original image (full size)
    original_pil = Image.open(upload_path).convert("RGB")
    original_w, original_h = original_pil.size

    # --- Resize copy for the model (256×256) ---
    resized = original_pil.resize((256, 256))
    img_array = np.array(resized)

    # Predict mask
    predMask = modelUNet.predict(np.expand_dims(img_array, axis=0), verbose=0)[0]
    predMask = np.squeeze(predMask)

    # Binary mask
    binary_mask = (predMask > 0.5).astype(np.uint8)

    # Create color mask (256x256)
    h, w = binary_mask.shape
    color_mask = np.zeros((h, w, 3), dtype=np.uint8)

    # Colors
    water_color = [0, 191, 255]    
    land_color  = [244, 164, 96]  

    color_mask[binary_mask == 0] = land_color
    color_mask[binary_mask == 1] = water_color

    # Convert to image
    color_pil = Image.fromarray(color_mask)

    # --- Resize mask BACK to original image size ---
    color_pil = color_pil.resize((original_w, original_h), Image.NEAREST)

    # Flood percentage calculation (correct: use original mask size)
    total_pixels = binary_mask.size
    flood_pixels = int(np.sum(binary_mask == 1))
    flood_percentage = (flood_pixels / total_pixels) * 100

    # Encode output mask to base64
    buffer = io.BytesIO()
    color_pil.save(buffer, format="PNG")
    mask_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return jsonify({
        "success": True,
        "mask": mask_base64,
        "flood_percentage": round(flood_percentage, 2),
        "has_flood": flood_percentage > 1,
        "message": f"Flood detection successful. Flood coverage: {flood_percentage:.2f}%"
    })


@app.route("/human-upload", methods=["POST"])
@login_required
def human_upload():
    if "image" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"success": False, "error": "No image selected"}), 400

    # Save uploaded image
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(upload_path)

    # Read the image in original size
    img = cv2.imread(upload_path)
    if img is None:
        return jsonify({"success": False, "error": "Failed to load image"}), 400

    original_img = img.copy()

    # Run custom model (e.g., object detection) on the image
    results_custom = custom_model.predict(upload_path, conf=0.5, verbose=False)

    # Draw custom model bounding boxes
    pred_img = original_img.copy()
    custom_confidences = []
    for box, cls, conf in zip(results_custom[0].boxes.xyxy,
                              results_custom[0].boxes.cls,
                              results_custom[0].boxes.conf):
        x1, y1, x2, y2 = map(int, box)
        label = f"{results_custom[0].names[int(cls)]} {conf*100:.1f}%"
        cv2.rectangle(pred_img, (x1, y1), (x2, y2), (0, 0, 0), 2)
        cv2.putText(pred_img, label, (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        custom_confidences.append(float(conf))

    # Run human detection model on the same original image with custom predictions drawn
    results_human = human_model.predict(pred_img, conf=0.25, classes=[0], verbose=False)

    # Draw human bounding boxes
    human_confidences = []
    for box, cls, conf in zip(results_human[0].boxes.xyxy,
                              results_human[0].boxes.cls,
                              results_human[0].boxes.conf):
        x1, y1, x2, y2 = map(int, box)
        cv2.rectangle(pred_img, (x1, y1), (x2, y2), (0, 0, 0), 2)
        cv2.putText(pred_img, f"Human {conf*100:.1f}%",
                    (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        human_confidences.append(float(conf))

    # Count people and get max confidence
    people_count = len(results_custom[0].boxes) + len(results_human[0].boxes)
    all_confidences = custom_confidences + human_confidences
    max_conf = round(max(all_confidences)*100, 2) if all_confidences else 0

    # Encode images to base64 for response
    original_b64 = encode_image(original_img)
    final_b64 = encode_image(pred_img)

    return jsonify({
        "success": True,
        "people_count": people_count,
        "confidence": max_conf,
        "processing_time": 1.2,  # optional: calculate real time if needed
        "original_image": original_b64,
        "bounding_boxes": final_b64,
        "message": f"Human detection completed. Found {people_count} person(s)."
    })


def encode_image(image):
    _, buffer = cv2.imencode(".png", image)
    return base64.b64encode(buffer).decode("utf-8")

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/debug-session')
def debug_session():
    """Debug endpoint to see current session"""
    return jsonify({
        'session': dict(session),
        'user_id': session.get('user_id'),
        'username': session.get('username'),
        'authenticated': 'user_id' in session,
        'session_keys': list(session.keys())
    })

@app.route('/force-clear-session')
def force_clear_session():
    """Force clear session"""
    print(f"[FORCE-CLEAR] Before: {dict(session)}")
    session.clear()
    print(f"[FORCE-CLEAR] After: {dict(session)}")
    return jsonify({
        'success': True,
        'message': 'Session cleared',
        'session': dict(session)
    })

@app.route('/send-flood-alert', methods=['POST'])
def send_flood_alert():
    try:
        default_email = app.config.get('MAIL_USERNAME', 'floodalert@example.com')

        if not app.config['MAIL_USERNAME'] or not app.config['MAIL_PASSWORD']:
            return jsonify({
                'success': False,
                'error': 'Email service is not configured.'
            }), 500

        msg = Message(
            subject='Flood Alert - Immediate Action Required',
            recipients=[default_email],
            body=f'''FLOOD ALERT - IMMEDIATE ACTION REQUIRED

A flood has been detected in your area. Please take necessary precautions and follow safety guidelines.

Stay safe and evacuate to higher ground if necessary.

Best regards,
Flood Rescue Net Team''',
            html=f'''<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #ff6b6b; border-bottom: 3px solid #ff6b6b; padding-bottom: 10px;">
            🌊 FLOOD ALERT - IMMEDIATE ACTION REQUIRED
        </h2>
        <p>A flood alert has been triggered.</p>
        <p style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
            <strong>A flood has been detected in your area.</strong> Please take necessary precautions and follow safety guidelines.
        </p>
        <h3>Safety Guidelines:</h3>
        <ul>
            <li>Evacuate to higher ground immediately if you are in a flood-prone area</li>
            <li>Avoid walking or driving through floodwaters</li>
            <li>Stay informed through local news and weather updates</li>
            <li>Keep emergency supplies ready</li>
            <li>Follow instructions from local authorities</li>
        </ul>
        <p style="margin-top: 30px;">Stay safe!</p>
        <p><strong>Flood Rescue Net Team</strong></p>
    </div>
</body>
</html>'''
        )

        mail.send(msg)

        return jsonify({
            'success': True,
            'message': 'Flood alert email sent successfully'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to send email: {str(e)}'
        }), 500

@app.route('/gemini.png')
def serve_gemini_image():
    return send_from_directory('.', 'gemini.png')

@app.route('/human-detection.jpg')
def serve_human_detection_image():
    return send_from_directory('.', 'human detection.jpg')

if __name__ == '__main__':
    try:
        print("Initializing Services...")
        
        print("Initializing MongoDB Database...")
        if init_db(app):
            print("✅ MongoDB Database ready!")
        else:
            print("❌ MongoDB Database initialization failed.")
            print("   Make sure MongoDB is running on localhost:27017")
        
        print("Initializing Gemini Chatbot...")
        try:
            api_key = os.environ.get('GEMINI_API_KEY', 'AIzaSyALx30jNk1FHRYtNdFLnkL_pAylOye2prI')
            model, error = initialize_gemini(api_key)
            if error:
                print(f"⚠️ Gemini chatbot warning: {error}")
            else:
                print("✅ Gemini chatbot ready!")
        except Exception as e:
            print(f"⚠️ Gemini chatbot error: {e}")
        
        print("Starting Flask server...")
        app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False, threaded=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        