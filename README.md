<div align="center">

# 🤖 Miniature AI-Enabled Robot with Cognitive Capabilities

**A voice-controlled AI desk robot built on a Raspberry Pi: it listens, thinks and talks back.**

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-3%20Model%20B+-A22846?logo=raspberrypi&logoColor=white)
![Perplexity API](https://img.shields.io/badge/AI-Perplexity%20API-20808D)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

</div>

A compact, low-cost **stationary desk robot** built on a **Raspberry Pi 3 Model B+**. Speech goes in through a USB mic, the **Perplexity API** handles the reasoning, and answers come out of a speaker. It also has a Pi camera for basic visual awareness.

> 🛠️ Designed and built by **Prathik N** · B.Tech ECE, VIT-AP University<br>
> Under the guidance of **Prof. Balusa Bhanu Chander**

| Final prototype | Component locations |
|:---:|:---:|
| <img src="images/prototype.jpg" width="320"> | <img src="images/prototype_labelled.jpg" width="320"> |

---

## Contents

- [What it does](#what-it-does)
- [How it works](#how-it-works)
- [Hardware](#hardware)
- [Results](#results)
- [Getting started](#getting-started)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Future scope](#future-scope)

## What it does

- **Voice conversation:** ask anything out loud and the robot answers in speech
- **Cloud AI reasoning:** the Perplexity API gives context-aware answers on low-cost hardware
- **Vision:** "capture image" takes a photo and "analyze" describes what the camera sees
- **Button control:** hold the GPIO button for 3 s to capture a burst of 5 photos
- **Remote access:** RealVNC Server for monitoring and debugging from another device

Most low-cost robots focus on motion. This one focuses on **cognition and communication**, as a hands-on platform for human-centred AI in education.

## How it works

<p align="center"><img src="images/data_flow.jpg" width="640" alt="Data flow diagram"></p>

1. The user speaks a command or question into the microphone.
2. **SpeechRecognition** turns the audio into text.
3. The text goes to the **Perplexity API**, which works out a meaningful answer.
4. **pyttsx3** turns the answer into speech, played through the 3 W speaker.
5. If asked, the **Pi camera** captures an image for visual analysis.

### Voice commands

| Say | What happens |
|---|---|
| "capture image" | Takes a photo with the Pi camera |
| "analyze" | Describes the last captured photo |
| "goodbye" / "stop" | Shuts the robot down |
| Anything else | Sent to the AI as a question, answer spoken aloud |

## Hardware

| Component | Purpose |
|---|---|
| Raspberry Pi 3 Model B+ | Main processing unit |
| 5MP Raspberry Pi Camera Module | Visual perception |
| USB microphone | Speech input |
| Mini 3W 4Ω speaker | Voice output |
| Push button (GPIO 17 → GND) | Long press for burst capture |
| SanDisk Ultra 32 GB microSDXC | Raspberry Pi OS and storage |
| A4 craft foam board (3 mm) | Lightweight pyramid enclosure |

| Wiring | Layout |
|:---:|:---:|
| <img src="images/hardware_setup.jpg" width="360"> | <img src="images/hardware_layout.jpg" width="360"> |

## Results

From our tests, as given in the project report:

| Metric | Result |
|---|---|
| Speech recognition accuracy (quiet room) | 90–92% |
| Speech recognition accuracy (moderate noise) | 80–85% |
| End-to-end response time (STT → API → TTS) | about 2–3 s |
| Stability | No overheating or crashes over long sessions |

The camera captured clear images in good light, and simple objects such as bottles, pens and phones were recognised.

## Getting started

~~~bash
# on the Raspberry Pi
sudo apt install python3-pyaudio espeak-ng flac
git clone https://github.com/prathiknaveen/mini-ai-robot.git
cd mini-ai-robot
pip install -r requirements.txt

export PERPLEXITY_API_KEY="pplx-your-key"     # get one at perplexity.ai
python3 src/robot.py
~~~

Then try: *"What is the tallest mountain in India?"*, *"capture image"*, *"analyze"*, or *"goodbye"* to stop.

> [!WARNING]
> Never commit your API key. Keep it in an environment variable (see **.env.example**).

## Project structure

~~~
mini-ai-robot/
├── src/
│   └── robot.py          # voice loop, Perplexity API, camera, GPIO button
├── images/               # prototype photos and diagrams
├── requirements.txt      # Python dependencies
├── .env.example          # API key template
└── LICENSE
~~~

## Tech stack

Python · SpeechRecognition · pyttsx3 · Perplexity API · picamera2 / picamera · RPi.GPIO · OpenCV · RealVNC · Raspberry Pi OS

## Future scope

- Emotion and face recognition (Haar cascades or CNN models)
- An offline, on-device language model for privacy and use without internet
- Gesture and motion tracking
- Support for more languages
- Wheels or actuators to turn it into a semi-autonomous mobile robot

## References

1. D. Allwin Sanjay, "Simple implementation of AI functionalities such as classification, regression, and recognition on low-cost robotics platforms," IJSET, Vol. 12, Issue 2, 2024.
2. A. B. Rashid, "AI revolutionizing industries worldwide: A comprehensive review," ScienceDirect, 2024.
3. L. Takahashi, "Democratizing automation and the evolution towards true AI-driven robotics," PMC, 2025.

## 👨‍💻 Creator

**Prathik N**, B.Tech Electronics & Communication Engineering, VIT-AP University

Creator of this robot: from the idea and hardware build to the software that ties speech, AI and vision together.

[![GitHub](https://img.shields.io/badge/GitHub-prathiknaveen-181717?style=flat-square&logo=github)](https://github.com/prathiknaveen)

## License

Released under the [MIT License](LICENSE).
