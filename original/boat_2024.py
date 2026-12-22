# The original program, copied by hand in 2026 from the screenshots in my 2024 slides.
# Nothing was changed, so the comments are in French. It needs a Raspberry Pi with a camera.
from PIL import Image
import matplotlib.pyplot as plt
from picamera import PiCamera
from numpy import asarray
import RPi.GPIO as GPIO
import time
import numpy as np

# Variables globales
i = 0
Lx = []
Ly = []
angles = []
temps = []

# Initialisation du mode GPIO
GPIO.setmode(GPIO.BCM)  # Utilise la numérotation BCM
GPIO.setwarnings(False)  # Désactive les avertissements

# Définition des broches pour l'ESC et le servomoteur
ESC_PIN = 18
SERVO_PIN = 17

# Configuration des broches comme sortie
GPIO.setup(ESC_PIN, GPIO.OUT)
GPIO.setup(SERVO_PIN, GPIO.OUT)

# Initialisation du PWM pour l'ESC et le servomoteur
esc = GPIO.PWM(ESC_PIN, 50)  # Fréquence de 50 Hz pour l'ESC
servo = GPIO.PWM(SERVO_PIN, 50)  # Fréquence de 50 Hz pour le servomoteur

# Démarrage du PWM avec un cycle de service de 0
esc.start(0)
servo.start(0)
print("Initialisation")

# Fonction pour calculer la couleur moyenne
def couleur_moyenne(T):
    sommer = 0
    for i in range(len(T)):
        for j in range(len(T[i])):
            sommer += T[i][j][0]  # Addition des valeurs de la composante rouge
    moyr = sommer / (len(T) * len(T[i]))  # Calcul de la moyenne
    return moyr

# Fonction pour trouver les points avec une différence de couleur significative
def ecartcouleurmoyrouge(T):
    Lcoord = []
    moyr = couleur_moyenne(T)
    for i in range(len(T)):
        for j in range(len(T[i])):
            if abs(int(T[i][j][0]) - moyr) > 65:  # Seuil de différence
                Lcoord.append([i, j])
    return Lcoord


# Fonction pour calculer le barycentre
def barycentresimple(fonction):
    L = fonction
    sommex = 0
    sommey = 0
    for coord in L:
        sommex += coord[1]
        sommey += len(fonction) - coord[0]
    xg = sommex / len(L)
    yg = sommey / len(L)
    return xg, yg

def analyseimage(L):
    x = []
    y = []
    sommex = 0
    sommey = 0
    for coord in L:
        sommex += coord[1]
        sommey += len(L) - coord[0]
        x.append(coord[1])
        y.append(len(L) - coord[0])
    xg, yg = sommex / len(L), sommey / len(L)
    plt.scatter(xg, yg, c='red', marker='+')
    plt.scatter(x, y, s=0.1)
    plt.xlim(0, 1080)
    plt.ylim(0, 720)
    plt.title('Analyse image')
    plt.xlabel('x')
    plt.ylabel('y')
    plt.savefig('nuage.png')
    plt.show()
    time.sleep(0.5)
    plt.close()

# Fonction pour calculer l'angle
def angle(x, y):
    phicam = 54 * (2 * np.pi) / 360
    b = np.arctan(((x - 160) / 160) * np.tan(phicam / 2))
    b = b * 360 / (2 * np.pi)
    signeb = b / abs(b)
    if abs(b) > 10:
        return b - signeb * 5
    else:
        return b - 2 * signeb

# Fonction pour définir la vitesse de l'ESC
def set_esc_speed(duty_cycle):
    esc.ChangeDutyCycle(duty_cycle)


# Fonction pour définir l'angle du servomoteur
def set_servo_angle(angle):
    duty_cycle = (angle + 90) / 18 + 2.5
    servo.ChangeDutyCycle(duty_cycle)
camera = PiCamera()

try:
    set_esc_speed(7.5)

    while True:
        i += 1

        # Prise d'une photo
        camera.resolution = (1080 , 720)
        camera.capture("photo%02d.jpg" % i)

        # Traitement de l'image
        img = Image.open("photo%02d.jpg" % i)
        T = asarray(img)
        Listepoints = ecartcouleurmoyrouge(T)
        xg, yg = barycentresimple(Listepoints)

        analyseimage(Listepoints)

        # Calcul de l'angle
        anglecalcule = angle(xg, yg)
        print(anglecalcule)

        # Contrôle du servomoteur
        set_servo_angle(anglecalcule)


finally:
    esc.stop()
    servo.stop()
    GPIO.cleanup()
    camera.close()
