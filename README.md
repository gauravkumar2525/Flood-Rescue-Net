# 🌊 Flood Rescue Net

Flood Rescue Net is an AI-powered disaster management and rescue assistance platform designed to help identify flood-affected regions, locate stranded individuals, and provide timely alerts to nearby residents.

The system combines Computer Vision, Deep Learning, and Generative AI to assist rescue teams and improve emergency response during flood situations.

---

## 🚀 Features

### 1. Flood Area Segmentation

Uses a custom U-Net segmentation model to analyze images and identify flooded and non-flooded regions.

* Detects water-covered areas
* Generates segmentation masks
* Helps estimate flood extent
* Supports disaster assessment and planning

### 2. Human Detection in Flooded Areas

Uses YOLOv8-based object detection to identify people trapped or stranded in flood-affected regions.

* Detects humans in images
* Draws bounding boxes around detected individuals
* Assists rescue teams in locating people quickly
* Improves rescue operation efficiency

### 3. AI Rescue Assistant (Gemini API)

Integrated with Google's Gemini API to provide intelligent disaster-related assistance.

Capabilities include:

* Flood safety guidance
* Emergency recommendations
* Rescue-related information
* User queries and assistance
* Disaster preparedness suggestions

### 4. Automated Email Alert System

The platform can send warning notifications to residents located near flood-prone or affected areas.

Example alerts include:

* Avoid traveling outside
* Flood warning notifications
* Emergency preparedness instructions
* Safety recommendations

---

## 🛠️ Tech Stack

### Backend

* Python
* Flask

### Machine Learning

* TensorFlow / Keras
* U-Net Segmentation Model
* YOLOv8 Object Detection

### AI Integration

* Google Gemini API

### Frontend

* HTML
* CSS
* JavaScript

### Database

* SQLite

---

## 📂 Project Structure

```text
Flood-Rescue-Net/
│
├── app.py
├── auth.py
├── chatbot_gemini.py
├── database.py
├── login.py
│
├── templates/
├── static/
│
├── final_yolo_model.pt
├── yolov8m.pt
├── unet_flood_segmentation.keras
│
├── requirements.txt
└── README.md
```

---

## 📥 Model Downloads

Due to GitHub's file size limitations, the trained models are hosted separately.

Download the following files and place them in the project root directory:

### U-Net Flood Segmentation Model

Download:
https://drive.google.com/file/d/1Mn9CazVNIQWZRz66kU1zRzhU133HelUL/view?usp=sharing

File:

```text
unet_flood_segmentation.keras
```

### Human Detection Model

Download:
https://drive.google.com/file/d/1EP9l3zwwKHW5xAEbK7PjqYsRoBEJ5U4h/view?usp=sharing

File:

```text
final_yolo_model.pt
```

### YOLOv8 Base Model

Download:
https://drive.google.com/file/d/1htSOV1wLVp8iAullfcuBu17JAjvtJdMR/view?usp=sharing

File:

```text
yolov8m.pt
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/gauravkumar2525/Flood-Rescue-Net.git
cd Flood-Rescue-Net
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Configuration

Create a `.env` file and add your Gemini API key:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

---

## ▶️ Run Application

```bash
python app.py
```

or

```bash
run.bat
```

The application will be available at:

```text
http://localhost:5000
```

---

## 🎯 Use Cases

* Disaster Management
* Flood Monitoring
* Emergency Response
* Rescue Operations
* Public Safety Alerts
* Flood Risk Assessment

---

## Future Improvements

* Real-time CCTV integration
* Drone-based flood monitoring
* GPS-based rescue tracking
* Live weather integration
* Mobile application support
* Satellite image processing

---

## Author

**Gaurav Kumar**

GitHub:
https://github.com/gauravkumar2525

LinkedIn:
https://www.linkedin.com/in/gaurav-kumar-software-engineer/

---

## License

This project is intended for educational, research, and disaster management purposes.
