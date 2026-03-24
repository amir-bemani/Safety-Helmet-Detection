# Real-Time Safety Helmet Detection System

## Overview
This project focuses on developing a real-time computer vision system designed to enhance safety protocols within industrial settings. Utilizing the YOLOv8 object detection model and advanced image processing techniques, the system automatically identifies individuals and verifies their compliance with safety helmet regulations.

## Features
- **Real-time Person Detection:** At its core, the system precisely and rapidly identifies the presence of individuals within live video streams using YOLOv8.
- **Intelligent Helmet Analysis:** Upon person detection, the system analyzes the head region to confirm the presence of a safety helmet, based on typical color spectrums (yellow, red, blue, green). Custom masks and filters are applied to exclude similar skin tones, optimizing detection accuracy without needing a secondary heavy ML model.
- **Continuous Monitoring and Reporting:** The system continuously displays real-time counts of individuals with and without helmets directly on the video output. A comprehensive log of "No Helmet" violations and precise timestamps, along with final summary statistics, is maintained during the monitoring session.

## Technologies Used
- **Python 3**
- **OpenCV (cv2):** For image processing, color space conversions (HSV), masking, and rendering the GUI.
- **NumPy:** For high-performance array manipulations and color filtering thresholds.
- **Ultralytics YOLOv8:** For robust real-time object/person detection.

## Project Structure
- `Helmet_Detection.py`: The executable Python script for running the real-time detection pipeline based on standard practices.
- `Helmet_Detection.ipynb`: The primary Jupyter Notebook documenting the development, containing detailed setup instructions, code explanations, and the main monitoring logic loop.
- `requirements.txt`: Python dependencies required for the project.
- `setup_and_run.bat` & `setup_and_run.sh`: Automated scripts for creating virtual environments, installing dependencies, and running the project smoothly on Windows, Mac, or Linux.
- `yolov8n.pt`: The pre-trained YOLOv8 Nano model weights used for pedestrian detection.
- `Project_Report.pdf` & `Project_Presentation.pptx`: Detailed project reports and presentations showcasing methodology, academic background, and evaluation metrics.
- `sample_output.jpg`: A sample output image of the detection system.

## How to Run

### Option 1: Quick Start (Automated Scripts)
If you simply want to test the project, you can use the provided automated setup scripts. These will automatically create a virtual environment, install requirements, and run the program on your webcam natively.
- **Windows:** Double-click `setup_and_run.bat` or run it via terminal.
- **Linux/Mac:** Open standard terminal and run `bash setup_and_run.sh`

### Option 2: Manual Installation
1. Ensure Python 3.7+ is installed on your system.
2. Clone/download the project and open a terminal in the folder.
3. (Optional but Recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
4. Install all dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the detection script (defaults to webcam `0`):
   ```bash
   python Helmet_Detection.py
   ```
   *To run on a specific video file or different camera, use the `--source` argument:*
   ```bash
   python Helmet_Detection.py --source path/to/video.mp4
   ```

### Using the Program
Once started, the system will begin analyzing the default webcam feed (`video_source = 0`). The live stream with drawn bounding boxes and violation counts will open in a new window.
Press `q` on your keyboard to quit the detection window at any time and generate the final session report.

*Author: Amirhossein Bemani vandish*
