# OpenCV HDR Pipeline

Generador completo de imágenes **HDR (High Dynamic Range)** a partir de fotos con diferentes tiempos de exposición.  
Este proyecto implementa un *pipeline* real de fotografía computacional usando **OpenCV**, **NumPy**, **Pillow** y **Matplotlib**.

## 🚀 Características principales

- 📂 **Lectura automática** de imágenes desde una carpeta
- 🕒 **Extracción del tiempo de exposición** desde EXIF o desde el nombre del archivo
- 🎯 **Alineación** de imágenes con el algoritmo **MTB (Median Threshold Bitmap)**
- 📈 **Estimación de la Camera Response Function (CRF)** usando el método de **Debevec**
- 🌈 **Fusión HDR** mediante `MergeDebevec`
- 🎨 Aplicación de **Tonemapping** con tres algoritmos:
  - Drago
  - Reinhard
  - Mantiuk
- 💾 **Guardado automático** en una carpeta de resultados organizada
- 🧼 Normalización y limpieza de valores NaN/inf para evitar artefactos

---

## 📦 Instalación

### Requisitos

Python 3.8 o superior  
Librerías necesarias:

```bash
pip install opencv-python opencv-contrib-python numpy pillow matplotlib
📁 Estructura del proyecto
arduino
Copiar código
📂 proyecto/
│── exposiónfotos.py
│── 📂 fotos/              # imágenes de entrada (LDR)
│── 📂 resultados_hdr/     # se crea automáticamente
│── README.md
▶️ Ejecución
Coloca tus imágenes con distintas exposiciones dentro de la carpeta fotos/

Ejecuta el script:

bash
Copiar código
python exposiónfotos.py
Las imágenes generadas (Drago, Reinhard, Mantiuk) aparecerán en:

Copiar código
resultados_hdr/
🎯 Pipeline HDR que implementa este proyecto
Lectura de imágenes

Obtención de tiempos de exposición

Desde EXIF (ExposureTime)

Desde el nombre del archivo (regex)

Alineación MTB

Calibración CRF (Debevec)

Fusión HDR

Tonemapping

Drago

Reinhard

Mantiuk

Guardado y normalización

🧠 Detalles técnicos
🔹 Alineación (MTB)
El algoritmo MTB permite alinear imágenes rápidamente ignorando variaciones de iluminación.

🔹 CRF — Camera Response Function
Se estima con createCalibrateDebevec() para corregir cómo la cámara transforma la luz real en valores de píxel.

🔹 MergeDebevec
Genera la imagen HDR combinando la radiancia correcta de cada píxel.

🔹 Tonemapping
Convierte el HDR real (valores float32 > 255) en una imagen LDR visible en monitores.

🖼 Resultados obtenidos
(Opcional: añade tus 3 imágenes resultantes aquí)

Copiar código
resultados_hdr/
│── ldr-Drago.jpg
│── ldr-Reinhard.jpg
│── ldr-Mantiuk.jpg
