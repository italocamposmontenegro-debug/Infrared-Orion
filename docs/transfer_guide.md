# Guía de Transferencia - Infrared Orion

Para mover esta aplicación a otro computador y que funcione correctamente, sigue estos pasos. La aplicación depende de archivos de código (en GitHub) y archivos de datos pesados (modelos de IA) que no se suben a la nube.

## 1. Obtener el Código
Tienes dos opciones:

### Opción A: Usando GitHub (Recomendado)
1. En el nuevo computador, instala [Git](https://git-scm.com/).
2. Abre una terminal y clona el repositorio:
   ```bash
   git clone https://github.com/italocamposmontenegro-debug/Infrared-Orion.git
   ```

### Opción B: Copia Manual (USB o Drive)
1. Comprime la carpeta `infrared-orion` en un archivo `.zip`.
2. Cópialo al nuevo computador y descomprímelo.

---

## 2. Archivos Críticos (¡IMPORTANTE!)
Debido a su tamaño, los modelos de IA están en el `.gitignore` y **no se suben a GitHub**. Debes copiarlos manualmente si usaste la Opción A:

1. **Modelo de Riesgo:** Copia el archivo `data/models/gma_rf_v2.pkl` a la misma carpeta en el nuevo PC.
2. **Modelo de Pose:** Copia el archivo `yolov8n-pose.pt` a la raíz del proyecto.

---

## 3. Configuración del Entorno
En el nuevo computador, asegúrate de tener instalado:
- **Python 3.10 o superior.**
- **Node.js 18 o superior.**

### Instalación de Dependencias
Abre una terminal en la carpeta del proyecto y ejecuta:

1. **Backend:**
   ```bash
   pip install -r requirements.txt
   pip install fastapi uvicorn python-multipart
   ```

2. **Frontend:**
   ```bash
   cd app/frontend
   npm install
   ```

---

## 4. Ejecución
Una vez todo esté instalado, simplemente ejecuta el archivo:
`start_app.bat`

Esto iniciará tanto el servidor de análisis como la interfaz visual.
