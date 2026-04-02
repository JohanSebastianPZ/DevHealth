import os
import sys

# Forzar implementación de Python para evitar conflictos de descriptores en Mac
os.environ['PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION'] = 'python'

import cv2
import mediapipe as mp
import time
import database_helper

# Inicializar DB
database_helper.inicializar_db()

# Configuración MediaPipe
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Inicialización Ultra-Ligera para Mac ARM
pose = mp_pose.Pose(
    model_complexity=0,      # Fuerza el uso del modelo Lite que acabamos de bajar
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)
calibracion_y = 0
ultimo_registro_ts = 0

print("🚀 DevHealth Vision iniciado.")
print("Acción: Pulsa 'c' sentado recto para calibrar.")

while cap.isOpened():
    success, image = cap.read()
    if not success: break

    key = cv2.waitKey(1) & 0xFF
    
    # Espejo y color
    image = cv2.flip(image, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = pose.process(image_rgb)

    if results.pose_landmarks:
        # Dibujar esqueleto
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # Lógica de postura (Nariz vs Hombros)
        landmarks = results.pose_landmarks.landmark
        nariz_y = landmarks[0].y
        hombros_y = (landmarks[11].y + landmarks[12].y) / 2
        distancia_actual = hombros_y - nariz_y

        color_circulo = (0, 255, 0) # Verde

        # Tecla de calibración
        if key == ord('c'):
            calibracion_y = distancia_actual
            print(f"📏 Calibrado a: {round(calibracion_y, 3)}")

        # Detección de mala postura
        if calibracion_y > 0:
            # Si la cabeza baja un 25% respecto a la calibración
            if distancia_actual < (calibracion_y * 0.75):
                color_circulo = (0, 0, 255) # Rojocv2.putText(image, "Pulsa Q para salir", (10, 470),
                cv2.putText(image, "Pulsa Q para salir", (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
                cv2.putText(image, "MALA POSTURA", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color_circulo, 3)
                
                # Guardar en DB cada 10 segundos
                ahora = time.time()
                if ahora - ultimo_registro_ts > 10:
                    database_helper.insertar_registro("MALA", distancia_actual)
                    ultimo_registro_ts = ahora

        # Indicador de estado en pantalla
        cv2.circle(image, (30, 30), 10, color_circulo, -1)

    cv2.imshow('DevHealth - Monitor de Salud', image)
    
    if key == 27 or key == ord('q'): # ESC o Q para salir
        break

cap.release()
cv2.destroyAllWindows()