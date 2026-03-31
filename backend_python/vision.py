import cv2
import mediapipe as mp
import database_helper
import time

# Configuración MediaPipe
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

cap = cv2.VideoCapture(0)
calibracion_y = 0
cont_mala_postura = 0

print("Presiona 'c' para calibrar tu postura ideal.")

while cap.isOpened():
    success, image = cap.read()
    if not success: break

    # Convertir a RGB para MediaPipe
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = pose.process(image_rgb)

    if results.pose_landmarks:
        # Puntos clave: Nariz (0), Hombro Izq (11), Hombro Der (12)
        landmarks = results.pose_landmarks.landmark
        nariz_y = landmarks[0].y
        hombros_y = (landmarks[11].y + landmarks[12].y) / 2
        
        distancia_actual = hombros_y - nariz_y

        # Dibujar en pantalla (opcional para debug)
        cv2.putText(image, f"Dist: {round(distancia_actual, 3)}", (50, 50), 1, 1, (0, 255, 0), 2)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('c'):
            calibracion_y = distancia_actual
            print(f"Calibrado a: {calibracion_y}")

        # Lógica de detección
        if calibracion_y > 0:
            # Si la distancia cae un 20% respecto a la calibración
            if distancia_actual < (calibracion_y * 0.8):
                cont_mala_postura += 1
                if cont_mala_postura > 30: # ~1 segundo de persistencia
                    print("¡MALA POSTURA!")
                    database_helper.insertar_registro("MALA", distancia_actual)
                    cont_mala_postura = 0
            else:
                cont_mala_postura = 0

    cv2.imshow('DevHealth Vision', image)
    if cv2.waitKey(5) & 0xFF == 27: break # ESC para salir

cap.release()
cv2.destroyAllWindows()