from microbit import *
import radio
import random
import log
import music

log.set_labels('etat_sommeil')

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

image_chute_libre=Image("00900:"
                        "00900:"
                        "09990:"
                        "00900:"
                        "99999")

lune = Image("09990:"
             "99009:"
             "99000:"
             "99009:"
             "09990:")

wifi = Image("99900:"
              "00090:"
              "99009:"
              "00909:"
              "90909:")



def mesurer_son_et_mouvements(niveau_sonore, marge_de_mouvements, acceleration_initiale):
     
    if microphone.sound_level() > niveau_sonore or (marge_de_mouvements) < abs(accelerometer.get_strength() - acceleration_initiale):
        return True


def mesurer_sommeil_bebe():
        
    if accelerometer.was_gesture('freefall'):
            return('chute_libre')

    acceleration_initiale = accelerometer.get_strength()
    sleep(1000)# modifie le temps de mise à jour
    if mesurer_son_et_mouvements(400, 250, acceleration_initiale):
        return('tresagite')
    if mesurer_son_et_mouvements(60, 13, acceleration_initiale):
        return('agite')
    if mesurer_son_et_mouvements(-1, 12, acceleration_initiale):
        return('sommeil')




# --------------------------------------------------------------------------------------
# À partir d'ici, les définitions de fonctions servant à crypter la communication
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
    print("Ce message a été envoyé : ", message_crypte)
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
    #print("Décrypter le message et extrait  : ", message_decrypte)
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
        if nonce_recu not in l_nonces_recu:
            print("Le nonce", nonce_recu,"n'a jamais été recu auparavant")
            l_nonces_recu.append(nonce_recu)
            return True
        print("Le nonce", nonce_recu," a déjà été reçu auparavant")
        return False


def choisir_nonce():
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

    challenge_response = calculate_challenge_response(challenge)
    print("Calculer une réponse au challenge avec vigenere et le mot de passe, j'obtiens :", challenge_response)
    print("Envoyé, à travers le message, le challenge :", challenge)
    print("En attente d'un message ...")
    send_packet(key, "0x01", challenge)
    while True:
        message = radio.receive()
        if message:
            print("Reçu le message :", message)
            message = receive_packet(message, key)
            print("Le hash de la réponse reçu : ", message[2][4:])
            print("Et mon hash de la réponse du challenge précédemment calculé : ", hashing(challenge_response))
            if message[2][4:] == hashing(challenge_response):
                cle_session = motdepasse + challenge_response
                print("Les 2 hashs sont identiques")
                print("Fabriqué une clé de session avec le mot de passe et la réponse du challenge : ", cle_session)
                return cle_session

                
    



def main():
    return True


# --------------------------------------------------------------------------------------
# À partir d'ici, la partie du code s'exécutant
# --------------------------------------------------------------------------------------


l_nonces_utilise = []
l_nonces_recu = []
motdepasse = "12345"
challenge = "98217"
cle_session = ""


display.show(image_b)
cle_session = establish_connexion(motdepasse)
display.show(Image.YES)
sleep(1000)
display.clear()


phase_mesurer_sommeil = False



while True:
    display.show(Image.HAPPY)
    if button_b.was_pressed():
        send_packet(cle_session, "adef", "vouloir")

    
    message = radio.receive()
    try:
        message = receive_packet(message, cle_session)
        type = message[0]
        print(message)
        text = message[2][4:]
        if text == "ordre":
            phase_mesurer_sommeil = True
        if type == "compte_prise_lait":
            display.show(text)
            sleep(5000)
            display.clear()
    except:
        pass

    if phase_mesurer_sommeil:
        display.show(lune)
    while phase_mesurer_sommeil: # analyser le sommeil
        sleep(1000)
        message_etat_sommeil = mesurer_sommeil_bebe()
        valeur_log = 0
        if message_etat_sommeil == 'sommeil':
            valeur_log = 1
        elif message_etat_sommeil == 'agite':
            valeur_log = 2
        elif message_etat_sommeil=='tresagite':
            valeur_log = 3
        elif message_etat_sommeil== 'chute libre':
            valeur_log= 4
        log.add(etat_sommeil=valeur_log)
        if message_etat_sommeil == 'tresagite':
            music.set_tempo(bpm=70)
            
        print(message_etat_sommeil)
        send_packet(cle_session, "a définir", message_etat_sommeil)
        send_packet(cle_session alerte_danger if message_etat_sommeil == 'chute_libre' else "??", message_etat_sommeil)
        display.scroll("..")
        display.clear()
        
        message = radio.receive()# arrêter d'analyser les sommeil
        try:
            message = receive_packet(message, cle_session)[2]
            text = message[4:]
            if text == "stop":
                phase_mesurer_sommeil = False
        except:
            pass











    