from microbit import *
import radio
import random
import log
import music

# --------------------------------------------------------------------------------------
# Ci-dessous, les images qui seront affichés sur l'écran LED du Micro:bit
# --------------------------------------------------------------------------------------

image_b = Image("99900:"
                "90900:"
                "99990:"
                "90090:"
                "99990")

image_agite = Image("00000:"
                    "09090:"
                    "00000:"
                    "99999:"
                    "00000")

image_tres_agite = Image("00000:"
                         "09090:"
                         "00000:"
                         "09990:"
                         "90009")

lune = Image("09990:"
             "99009:"
             "99000:"
             "99009:"
             "09990:")

wifi3 = Image("99900:"
              "00090:"
              "99009:"
              "00909:"
              "90909:")

wifi2 = Image("00000:"
              "00000:"
              "99000:"
              "00900:"
              "90900:")

wifi1 = Image("00000:"
              "00000:"
              "00000:"
              "00000:"
              "90000:")

# --------------------------------------------------------------------------------------
# Ci-dessous, les définitions des fonctions utilisées dans le programme.
# --------------------------------------------------------------------------------------

def quantite_mouvement(marge_de_mouvements, acceleration_initiale):
    """
    Retourne True si il y a eu une certaine quantité de mouvements depuis un certain temps.
    marge_de_mouvements : un entier
    acceleration_initial : un entier
    """
    if marge_de_mouvements < abs(accelerometer.get_strength() - acceleration_initiale):
        return True
    return False


def niveau_sonore_au_dessus_de(seuil):
    """
    Retourne True si le niveau sonore mesuré est supérieur à un certain seuil.
    seuil : un entier compris entre 0 et 255
    """
    if microphone.sound_level() > seuil:
        return True
    return False


def mesurer_potentielle_chute():
    """
    Retourne True si l'accéléromètre détecte une chute.
    """
    if accelerometer.is_gesture('freefall'):
        return True
    return False


def mesurer_sommeil_bebe():
    """
    Retourne l'état de sommeil du bébé sous forme d'un string.
    """
    acceleration_initiale = accelerometer.get_strength()
    sleep(500) # Temps entre la mesure de l'accélaration initiale et les mesures ultérieurs. 
    if mesurer_potentielle_chute() or quantite_mouvement(200, acceleration_initiale) or niveau_sonore_au_dessus_de(50): 
        return('tresagite')
    if quantite_mouvement(80, acceleration_initiale):
        return('agite')
    if quantite_mouvement(0, acceleration_initiale):
        return('sommeil')

def verifier_mot_passe():
    """
    Vérifie que l'utilisateur rentre le bon mot de passe. Nombres d'essais infinis.
    """
    mot_de_passe = ['a', 'b', 'a']
    mot_passe_rentre = []

    display.scroll("mot de passe")
    
    while True:
        display.show("?")
        
        if button_a.was_pressed():
            mot_passe_rentre.append('a')
            
        if button_b.was_pressed():
            mot_passe_rentre.append('b')
        
        if mot_passe_rentre == mot_de_passe:
            display.show(Image.YES)
            sleep(1100)
            return True
        
        if len(mot_passe_rentre) == len(mot_de_passe):
            display.show(Image.NO)
            mot_passe_rentre.clear()
            sleep(500)
            display.clear()


# --------------------------------------------------------------------------------------
# À partir d'ici, les définitions des fonctions servant à crypter la communication
# --------------------------------------------------------------------------------------


#Can be used to filter the communication, only the ones with the same parameters will receive messages
#radio.config(group=23, channel=2, address=0x11111111)
#default : channel=7 (0-83), address = 0x75626974, group = 0 (0-255)


def hashing(string):
	"""
	Hachage d'une chaîne de caractères fournie en paramètre.
	Le résultat est une chaîne de caractères.
	Attention : cette technique de hachage n'est pas suffisante (hachage dit cryptographique) pour une utilisation en dehors du cours.

	:param (str) string: la chaîne de caractères à hacher
	:return (str): le résultat du hachage
	"""
	def to_32(value):
		"""
		Fonction interne utilisée par hashing.
		Convertit une valeur en un entier signé de 32 bits.
		Si 'value' est un entier plus grand que 2 ** 31, il sera tronqué.

		:param (int) value: valeur du caractère transformé par la valeur de hachage de cette itération
		:return (int): entier signé de 32 bits représentant 'value'
		"""
		value = value % (2 ** 32)
		if value >= 2**31:
			value = value - 2 ** 32
		value = int(value)
		return value

	if string:
		x = ord(string[0]) << 7
		m = 1000003
		for c in string:
			x = to_32((x*m) ^ ord(c))
		x ^= len(string)
		if x == -1:
			x = -2
		return str(x)
	return ""
    
def vigenere(message, key, decryption=False):
    text = ""
    key_length = len(key)
    key_as_int = [ord(k) for k in key]

    for i, char in enumerate(str(message)):
        key_index = i % key_length
        #Letters encryption/decryption
        if char.isalpha():
            if decryption:
                modified_char = chr((ord(char.upper()) - key_as_int[key_index] + 26) % 26 + ord('A'))
            else : 
                modified_char = chr((ord(char.upper()) + key_as_int[key_index] - 26) % 26 + ord('A'))
            #Put back in lower case if it was
            if char.islower():
                modified_char = modified_char.lower()
            text += modified_char
        #Digits encryption/decryption
        elif char.isdigit():
            if decryption:
                modified_char = str((int(char) - key_as_int[key_index]) % 10)
            else:  
                modified_char = str((int(char) + key_as_int[key_index]) % 10)
            text += modified_char
        else:
            text += char
    return text
    
def send_packet(key, type, content):
    """
    Envoie de données fournie en paramètres
    Cette fonction permet de construire, de chiffrer puis d'envoyer un paquet via l'interface radio du micro:bit

    :param (str) key:       Clé de chiffrement
           (str) type:      Type du paquet à envoyer
           (str) content:   Données à envoyer
	:return none
    """
    
    nonce = choisir_nonce()
    contenu = nonce + content
    message = str(type) + "|" + str(len(contenu)) + "|" + str(contenu)
    message_crypte = vigenere(message, key)
    radio.on()
    radio.config(group=5)
    radio.send(message_crypte)


#Decrypt and unpack the packet received and return the fields value
def unpack_data(encrypted_packet, key):
    """
    Déballe et déchiffre les paquets reçus via l'interface radio du micro:bit
    Cette fonction renvoit les différents champs du message passé en paramètre

    :param (str) encrypted_packet: Paquet reçu
           (str) key:              Clé de chiffrement
	:return (srt)type:             Type de paquet
            (int)lenght:           Longueur de la donnée en caractères
            (str) message:         Données reçues
    """
    message_decrypte = vigenere(encrypted_packet, key, decryption=True)
    return message_decrypte
    


#Unpack the packet, check the validity and return the type, length and content
def receive_packet(packet_received, key):
    """
    Traite les paquets reçue via l'interface radio du micro:bit
    Cette fonction permet de construire, de chiffrer puis d'envoyer un paquet via l'interface radio du micro:bit
    Si une erreur survient, les 3 champs sont retournés vides

    :param (str) packet_received: Paquet reçue
           (str) key:              Clé de chiffrement
	:return (srt)type:             Type de paquet
            (int)lenght:           Longueur de la donnée en caractère
            (str) message:         Données reçue
    """
    message_decrypte = unpack_data(packet_received, key)
    message_decrypte = message_decrypte.split("|")
    print(message_decrypte[2][:4])
    if verifier_nonce(message_decrypte[2][:4]):
        return message_decrypte
    


#Calculate the challenge response
def calculate_challenge_response(challenge):
    """
    Calcule la réponse au challenge initial de connection avec l'autre micro:bit

    :param (str) challenge:            Challenge reçu
	:return (srt)challenge_response:   Réponse au challenge
    """
    reponse_challenge = vigenere(challenge, motdepasse)
    return reponse_challenge


def verifier_nonce(nonce_recu):
    """
    Vérifie que le nonce fourni en paramètre n'est pas un nonce déjà reçu.
    nonce_recu : un string 
    """
    if nonce_recu not in l_nonces_recu:
        l_nonces_recu.append(nonce_recu)
        return True
    return False


def choisir_nonce():
    """
    Retourne un nonce aléatoire de 4 chiffres différent des nonces précédemment utilisés.
    """
    while True:
        nonce_candidat = str(random.randint(1000, 9999))
        if nonce_candidat not in l_nonces_utilise:
            return nonce_candidat
        
    
#Ask for a new connection with a micro:bit of the same group
def establish_connexion(key):
    """
    Etablissement de la connexion avec l'autre micro:bit
    Si il y a une erreur, la valeur de retour est vide

    :param (str) key:                  Clé de chiffrement
	:return (srt)challenge_response:   Réponse au challenge
    """
    display.show(wifi1)
    sleep(1000)
    display.show(wifi2)
    sleep(1000)
    challenge_response = calculate_challenge_response(challenge)
    while True:                      # Vérifie si un message correct a été reçu avant d'(ré)envoyer le challenge
        message_recu = radio.receive()
        if message_recu != None:
            message_decrypte = receive_packet(message_recu, key)
            if message_decrypte[0] == "0x01":
                if message_decrypte[2][4:] == hashing(challenge_response):
                    cle_session = motdepasse + challenge_response
                    sleep(1000)
                    display.clear()
                    display.show(wifi3)
                    sleep(2000)
                    return cle_session            
        else:
            send_packet(key, "0x01", challenge)
            sleep(1000)

                
# --------------------------------------------------------------------------------------
# À partir d'ici, la partie du code s'exécutant
# --------------------------------------------------------------------------------------


l_nonces_utilise = []
l_nonces_recu = []
motdepasse = "65482"
challenge = "98217"
cle_session = ""


berceuse=(["C4:4", "C4:4", "G4:4", "G4:4",
              "A4:4", "A4:4", "G4:8",
              "F4:4", "F4:4", "E4:4", "E4:4"])

music.set_tempo(bpm=90)

main = False
phase_verification_mot_de_passe = True
phase_mesurer_sommeil = False

display.show(image_b)

while phase_verification_mot_de_passe:
    if button_b.was_pressed():
        if verifier_mot_passe():
            cle_session = establish_connexion(motdepasse)
            phase_verification_mot_de_passe = False
            main = True

            
while main:
    display.show(Image.HAPPY)
    
    message = radio.receive()
    if message:
        message = receive_packet(message, cle_session)
        type = message[0]
        text = message[2][4:]
        
        if type == "SOM1":
            phase_mesurer_sommeil = int(text) # = True
        if type == "LAI2":
            display.show(text)
            sleep(2000)
    
    
    if button_b.is_pressed():
        send_packet(cle_session, "LAI1", "")
        sleep(500)
        
    
    #################################
    #     Mesurer état sommeil      #
    #################################

    
    if phase_mesurer_sommeil:
        display.show(lune)
    while phase_mesurer_sommeil: # Envoie l'état de sommeil mesuré puis vérifie si un message a été reçu.
        sleep(1000)
        try:
            message_etat_sommeil = mesurer_sommeil_bebe()
            send_packet(cle_session, "SOM2", message_etat_sommeil)
        except:
            pass
            
        log.set_labels('etat_sommeil', timestamp=log.SECONDS)
        if message_etat_sommeil == 'sommeil':
            log.add({'etat_sommeil': 1})
        elif message_etat_sommeil == 'agite':
            log.add({'etat_sommeil': 2})
        elif message_etat_sommeil == 'tresagite':
            music.play(berceuse)
            log.add({'etat_sommeil': 3})

        message_recu = radio.receive()
        if message_recu != None:
            message_decrypte = receive_packet(message_recu, cle_session)
            type = message_decrypte[0]
            text = message_decrypte[2][4:]
            
            if type == "SOM0":
                phase_mesurer_sommeil = int(text) # = False