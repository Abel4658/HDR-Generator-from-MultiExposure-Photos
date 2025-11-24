import os
import cv2
import re
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from PIL.ExifTags import TAGS

base_dir = os.path.dirname(os.path.abspath(__file__))
fotos_dir = os.path.join(base_dir, "fotos")
result_dir = os.path.join(base_dir, "resultados_hdr")
os.makedirs(result_dir, exist_ok=True)

def obtener_imagenes_y_tiempos(folder):
    #aqui lo que hacemos es obtener las imagenes
    images = []
    times =[] 
    #Con esto recorremos la ruta indicada y guardamos todas las imagenes en el array images.
    for filename in sorted(os.listdir(folder)):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            path = os.path.join(folder, filename)
            img = cv2.imread(path)
            if img is None:
                print("No se puede leer la imagen:", path)
                continue
            #añadimos la imagen a la tupla de imagenes, para luego poder tratarlas.
            images.append(img)

            #ahora extraemos el tiempo de exposicion
            #leemos los metadatos de la imagen para obtener el tiempo de exposicion
            time = None
            try:
                with Image.open(path) as pil_img:
                    exif = pil_img._getexif()
            except Exception:
                exif = None

            if exif is not None:
                for tag, value in exif.items():
                    key = TAGS.get(tag)
                    if key == "ExposureTime":
                        # value normalemnte es una tupla (num, den) pero no siempre.
                        try:
                            if isinstance(value, tuple):
                                num, den = value
                                time = num / den
                            else:
                                # IFDRational u otro tipo convertible a float
                                time = float(value)
                        except Exception:
                            # por si acaso algo raro
                            time = None
                        break  # ya lo tenemos, salimos del bucle

            #Si no hay EXIF o no tiene ExposureTime → usar el nombre del archivo
            if time is None:
                print("buscamos en el nombre")
                match = re.search(r"[0-9]+(\.[0-9]+)?", filename)
                if match is None:
                    raise ValueError(
                        f"No se encontró tiempo de exposición ni en EXIF ni en el nombre para: {filename}"
                    )
                time = float(match.group(0))

            times.append(time)

    # Convertimos times a np.array float32 para que pueda ser utilizado por OpenCV
    times = np.array(times, dtype=np.float32)
    return images, times

                       

#Aqui hacemos una llamada al metodo para obetener las tuplas de imagenes y tiempos.
# Opción 1: raw string (recomendada)
images, times = obtener_imagenes_y_tiempos(fotos_dir)


# Opción 2: escapando cada barra
# images, times = obtener_imagenes_y_tiempos(
#     "C:\\Users\\abela\\OneDrive\\Escritorio\\IA\\Vision por computador\\CursosOpenCV\\ExposicionFotos\\fotos"
# )



#Ahora utilizaremos el emtodo MTB para alienar las imagenes 
    
# MTB = Median Threshold Bitmap.
#Es un método rápido para alinear varias fotos con distintas exposiciones, este algoritmo busca desplazar las imágenes para que queden alineadas píxel a píxel.

# Con esto creamos el objeto de alineación
alignMTB = cv2.createAlignMTB()

#ahora iniciamos el MTB 
alignMTB.process(images, images)

#Aqui aplicamos CRF
#CRF -> Sirve para describir como la camara convierte la luz real en un valor de pixel entre 0..255

#Creamos el objeto de Calibracion
calibrateDebevec = cv2.createCalibrateDebevec()

responseDebevec = calibrateDebevec.process(images, times)

x = np.arange(256, dtype=np.uint8)
y = np.squeeze(responseDebevec)

plt.figure(figsize=(30, 10))
plt.title("Debevec Inverse Camera Response Function", fontsize=24)
plt.xlabel("Measured Pixel Value", fontsize=22)
plt.ylabel("Calibrated Intensity", fontsize=22)
plt.xlim([0, 260])
plt.grid()
plt.plot(x, y[:, 0], "b", x, y[:, 1], "g", x, y[:, 2], "r")

#Ahora fusionamos las exposiciones en una imagen HDR 
'''
Teoría:

Aquí se hace el merge HDR:

    Entrada:

        images: lista de imágenes alineadas.

        times: tiempos de exposición.

        responseDebevec: CRF.

    Salida:

        hdrDebevec: imagen HDR en coma flotante (float32), rango de intensidades MUCHO mayor, no limitado a 0..255

Esta imagen HDR:

    No se puede mostrar directamente en una pantalla normal.

    Suele tener valores de luminancia muy grandes y dtype=float32.

'''
#Creamos el objeto
mergeDebevec = cv2.createMergeDebevec()

#iniciamos el merge HDR en este se combinan todas las imagenes con diferentes tiempos de exposición en un único maà HDR de radiancia, es decir elegimos la mejor radiancia para cada pixel.
hdrDebevec = mergeDebevec.process(images, times, responseDebevec)


#Ahora nos ocurre un problema, tenemos la imagan HDR, es decir tenemos una imagen con un rango alto y necesitamos que el rango sea entre 0..255 para que se pueda ver en cualquier monitor, por eso mismo necesitamos
#convertir la imagen a LDR esto lo conseguiremos utilizano Tonemapping
tonemapDrago = cv2.createTonemapDrago(1.0, 0.7) #1.0 -> famma 0.7 -> saturación 
ldrDrago = tonemapDrago.process(hdrDebevec) #hacemos el cambio a LDR
ldrDrago = 3 * ldrDrago #Ajustamos el brillo


#mostramos la imagen
plt.figure(figsize=(20, 10))
plt.imshow(np.clip(ldrDrago, 0, 1)[:,:,::-1])
plt.axis("off")

#Reinhard es otro algoritmo de tonemapping
tonemapReinhard = cv2.createTonemapReinhard(1.5, 0, 0, 0)
ldrReinhard = tonemapReinhard.process(hdrDebevec)

plt.figure(figsize=(20, 10))
plt.imshow(np.clip(ldrReinhard, 0, 1)[:,:,::-1])
plt.axis("off")

#Mantiuk es otro algoritmo de tonemapping
tonemapMantiuk = cv2.createTonemapMantiuk(2.2, 0.85, 1.2)
ldrMantiuk = tonemapMantiuk.process(hdrDebevec)
ldrMantiuk = 3 * ldrMantiuk

#Guardamos todas las imagenes creadas
out_drago = os.path.join(result_dir, "ldr-Drago.jpg")
cv2.imwrite(out_drago, np.clip(255*ldrDrago, 0, 255).astype(np.uint8))
print("Guardado:", out_drago)
out_reinhard = os.path.join(result_dir, "ldr-Reinhard.jpg")
cv2.imwrite(out_reinhard, np.clip(255*ldrReinhard, 0, 255).astype(np.uint8))
print("Guardado:", out_reinhard)
out_mantiuk = os.path.join(result_dir, "ldr-Mantiuk.jpg")
cv2.imwrite(out_mantiuk, np.clip(255*ldrMantiuk, 0, 255).astype(np.uint8))
print("Guardado:", out_mantiuk)

plt.figure(figsize=(20, 10))
plt.imshow(np.clip(ldrMantiuk, 0, 1)[:,:,::-1])
plt.axis("off")