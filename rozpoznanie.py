import cv2
import mediapipe as mp
import math

mp_pozycja = mp.solutions.pose
mp_rysowanie = mp.solutions.drawing_utils

film = cv2.VideoCapture("film.mp4")  # 0 - kamerka

pozycja = mp_pozycja.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

def oblicz_kat(a, b):
    return math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))

def wykryj(punkty):
    L_ramie = punkty[mp_pozycja.PoseLandmark.LEFT_SHOULDER]
    P_ramie = punkty[mp_pozycja.PoseLandmark.RIGHT_SHOULDER]
    L_reka = punkty[mp_pozycja.PoseLandmark.LEFT_WRIST]
    P_reka = punkty[mp_pozycja.PoseLandmark.RIGHT_WRIST]

    L_ramie_xy = (L_ramie.x, L_ramie.y)
    P_ramie_xy = (P_ramie.x, P_ramie.y)
    L_reka_xy = (L_reka.x, L_reka.y)
    P_reka_xy = (P_reka.x, P_reka.y)

    if abs(L_ramie.y - L_reka.y) < 0.05 and abs(P_ramie.y - P_reka.y) < 0.05 and abs(L_ramie.y - P_ramie.y) < 0.05:
        return "T"
    
    if (L_reka.y > L_ramie.y) and (P_reka.y > P_ramie.y) and abs(L_ramie.x-L_reka.x)<0.05 and abs(P_ramie.x-P_reka.x)<0.05:
        return "I"

    if abs(L_ramie.y - L_reka.y) < 0.05 and abs(P_ramie.x - P_reka.x) < 0.05 and P_reka.y < P_ramie.y:
        return "L"


    angle_left = oblicz_kat(L_ramie_xy, L_reka_xy)
    angle_right = oblicz_kat(P_ramie_xy, P_reka_xy)

    if -80 < angle_left < -30 and -150 < angle_right < -100:
        return "Y"

    return ""

while film.isOpened():

    sukces, klatka = film.read()
    if not sukces:
        break

    klatka = cv2.flip(klatka, 1)
    klatka_rgb = cv2.cvtColor(klatka, cv2.COLOR_BGR2RGB)

    wynik = pozycja.process(klatka_rgb)

    litera = ""

    if wynik.pose_landmarks:
        punkty = wynik.pose_landmarks.landmark
        litera = wykryj(punkty)
        mp_rysowanie.draw_landmarks(klatka, wynik.pose_landmarks, mp_pozycja.POSE_CONNECTIONS)


    cv2.putText(klatka, f"Litera: {litera}", (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    cv2.imshow("Output", klatka)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

film.release()

cv2.destroyAllWindows()
film.release()
