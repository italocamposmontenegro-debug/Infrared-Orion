# Infrared-Orion

Este repositorio contiene múltiples herramientas para rehabilitación neurokinésica.

## 📦 Proyectos

### 1. RehAPP v1.0
Aplicación "Local-First" para gestión clínica domiciliaria y razonamiento clínico basado en CIF.
- **Ruta:** `./RehAPP`
- **Tecnologías:** React, TypeScript, Vite, Dexie.js (IndexedDB).
- **Demo:** [https://italocamposmontenegro-debug.github.io/Infrared-Orion/](https://italocamposmontenegro-debug.github.io/Infrared-Orion/)

### 2. Infrared Orion - GMA Analysis System
Advanced computer vision application for early neuromotor assessment (General Movements Assessment - Prechtl).
- **Ruta:** `./app`
- **Tecnologías:** FastAPI, YOLOv8, Next.js.
- **Demo (Frontend Only):** [https://elcosmonauta.github.io/Infrared-Orion/](https://elcosmonauta.github.io/Infrared-Orion/)

---

## 🚀 Inicio Rápido (RehAPP)
```bash
cd RehAPP
npm install
npm run dev
```

## 🛠️ Tech Stack (GMA System)
- **Pose Estimation:** YOLOv8-pose
- **ML Model:** Random Forest (Trained on Synthetic + Real Clinical Data)
- **Backend:** FastAPI (Python)
- **Frontend:** Next.js 15, Tailwind CSS, Framer Motion, Recharts

## 📄 Documentación (GMA)
- [Clinical Specification](docs/clinical_specification_v1.md)
- [Video Recording Protocol](docs/video_recording_protocol.md)
