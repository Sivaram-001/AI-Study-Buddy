# AI Study Buddy

A Python webcam-assisted study companion that combines a focused study countdown with basic eye-closure monitoring and optional voice reminders.

## Features

- **Study timer:** starts a configurable countdown (25 minutes by default).
- **Webcam monitoring:** detects a face and tracks eye landmarks using MediaPipe Face Mesh.
- **Sleepiness reminder:** estimates eye closure using the eye aspect ratio (EAR) and gives a reminder when the eyes remain closed for a short period.
- **Voice alerts:** speaks reminders with `pyttsx3`; can be disabled.
- **Privacy-first local processing:** camera frames are processed locally and are not uploaded or recorded by this app.

> This is a learning/demo project, not a medical or fatigue-detection device. Eye tracking can be inaccurate depending on lighting, camera position, glasses, and individual differences. Use the reminders as prompts, not as a diagnosis.

## Requirements

- Python 3.9–3.11 recommended
- A working webcam
- Windows, macOS, or Linux

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

Start a 25-minute session:

```bash
python app.py
```

Choose a 45-minute session:

```bash
python app.py --minutes 45
```

Disable voice alerts:

```bash
python app.py --minutes 25 --no-voice
```

Use another webcam device index:

```bash
python app.py --camera 1
```

Press **Q** in the camera window to quit.

## Troubleshooting

- If the webcam does not open, close other apps using it and check camera permissions.
- If MediaPipe installation fails, use a supported Python version (Python 3.9–3.11) and reinstall from `requirements.txt`.
- On Linux, `pyttsx3` may require a system text-to-speech engine such as eSpeak.
- Improve lighting and position the camera near eye level for more reliable landmark detection.

## Project structure

```text
AI-Study-Buddy/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## License

No license has been specified yet.
