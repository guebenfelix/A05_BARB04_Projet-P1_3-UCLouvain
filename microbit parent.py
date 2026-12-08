from microbit import *
import radio
import random

# --------------------------------------------------------------------------------------
# Ci-dessous, les images qui seront affichés sur l'écran LED du Micro:bit
# --------------------------------------------------------------------------------------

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


image_p = Image("99990:"
                "90090:"
                "99990:"
                "90000:"
                "90000:")


dort = Image("09990:"
             "99009:"
             "99000:"
             "99009:"
             "09990:")


dortfade4 = Image("08880:"
                  "88008:"
                  "88000:"
                  "88008:"
                  "08880:")


dortfade3 = Image("06660:"
                  "66006:"
                  "66000:"
                  "66006:"
                  "06660:")


dortfade2 = Image("04440:"
                  "44004:"
                  "44000:"
                  "44004:"
                  "04440:")


dortfade1 = Image("02220:"
                  "22002:"
                  "22000:"
                  "22002:"
                  "02220:")


dortfade0 = Image("01110:"
                  "11001:"
                  "11000:"
                  "11001:"
                  "01110:")


lait = Image("00900:"
             "09990:"
             "09090:"
             "09990:"
             "09990:")


laitfade4 = Image("00800:"
                  "08880:"
                  "08080:"
                  "08880:"
                  "08880:")


laitfade3 = Image("00600:"
                  "06660:"
                  "06060:"
                  "06660:"
                  "06660:")


laitfade2 = Image("00400:"
                  "04440:"
                  "04040:"
                  "04440:"
                  "04440:")


laitfade1 = Image("00200:"
                  "02220:"
                  "02020:"
                  "02220:"
                  "02220:")


laitfade0 = Image("00100:"
                  "01110:"
                  "01010:"
                  "01110:"
                  "01110:")


incrementer_prise_lait = Image("00009:"
                               "00099:"
                               "09009:"
                               "99909:"
                               "09009:")


decrementer_prise_lait = Image("00009:"
                               "00099:"
                               "00009:"
                               "99909:"
                               "00009:")


image_confirmation_reussi =Image("90009:"
                                 "00000:"
                                 "00000:"
                                 "00000:"
                                 "90009:")


image_confirmation1 =Image("00000:"
                           "00000:"
                           "00000:"
                           "00000:"
                           "09000:")


image_confirmation2 =Image("00000:"
                           "00000:"
                           "00000:"
                           "90900:"
                           "09000:")


image_confirmation3 =Image("00000:"
                           "00000:"
                           "00090:"
                           "90900:"
                           "09000:")


image_confirmation4 =Image("00000:"
                           "00009:"
                           "00090:"
                           "90900:"
                           "09000:")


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

images_confirmation = [image_confirmation1, image_confirmation2, image_confirmation3, image_confirmation4]


# --------------------------------------------------------------------------------------
# Ci-dessous, les définitions des fonctions utilisées dans le programme
# --------------------------------------------------------------------------------------



def confirmation_reset():
    """
    Vérifie que l'utilisateur enfonce le bouton B pendant plusieurs secondes.
    """
    display.clear()
    check = 0
    if button_b.is_pressed():
        for i in images_confirmation:
            if button_b.is_pressed():
                display.show(i)
                sleep(800)
                check += 1
    if check == 4:
        for i in range(0, 5): # Petite animation pour confirmer l'exécution du reset
            sleep(250)
            display.show(image_confirmation_reussi)
            sleep(250)
            display.show(image_confirmation4)
        return True
    return False


def transition(image, changement):
    """
    Fait progressivement disparaitre une image puis apparaitre une autre.
    """
    l_lait = [laitfade0, laitfade1, laitfade2, laitfade3, laitfade4]
    l_dort = [dortfade0, dortfade1, dortfade2, dortfade3, dortfade4]

    l_utilise = l_dort
    if image == lait:
        l_utilise = l_lait

    if changement == 'apparait':
        for i in l_utilise:
            display.show(i)
            sleep(200)
            
    if changement == 'disparait':
        for i in range(len(l_utilise), 0, -1):
            display.show(l_utilise[i - 1])
            sleep(200)
        display.clear()

        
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


def repondre_requete_prise_lait():
    """
    Envoie à l'autre micro:bit (seulement lorsqu'il le demande) le nombres de prises de lait.
    """
    message = radio.receive()
    if message:
        message = receive_packet(message, cle_session)
        if message[0] == "LAI1":
            send_packet(cle_session, "LAI2", str(compteur_prises_lait))



    

# --------------------------------------------------------------------------------------
# Ci-desous, les définitions des fonctions servant à crypter la communication.
# La majorité d'entre-elles reçues dans le fichier "Parent/Baby_side_challenge.py"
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
    print(message_crypte)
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
    radio.on()
    radio.config(group=5)
    while True:
        sleep(100)
        message_recu = radio.receive()
        if message_recu != None:
            message_decrypte = receive_packet(message_recu, key)
            type_message = message_decrypte[0]
            if type_message == "0x01":
                challenge = message_decrypte[2][4:]
                challenge_response = calculate_challenge_response(challenge)
                hash_challenge_response = hashing(challenge_response)
                send_packet(key, "0x01", hash_challenge_response)
                cle_session = motdepasse + challenge_response
                display.show(wifi3)
                sleep(2000)
                return cle_session


def verifier_nonce(nonce_recu):
        """
        Vérifie que le nonce fourni en paramètre n'est pas un nonce déjà reçu.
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


# --------------------------------------------------------------------------------------
# Ci-dessous, la partie du code s'exécutant.
# --------------------------------------------------------------------------------------
    
l_nonces_utilise = []
l_nonces_recu = []
motdepasse = "65482"
cle_session = ""


compteur_prises_lait = 0


verification_mot_de_passe = True
mot_de_passe_correct = False

display.show(image_p)

while verification_mot_de_passe:
    if button_b.was_pressed():
        if verifier_mot_passe():
            cle_session = establish_connexion(motdepasse)
            verification_mot_de_passe = False
            mot_de_passe_correct = True
            
while mot_de_passe_correct:
    dans_menus = True
    dans_ss_menu_prises_lait = False
    dans_ss_menu_sommeil_bebe = False

    
    menu_actuel = lait
    menu_suivant = dort

    
    ss_menu_lait_1 = incrementer_prise_lait
    ss_menu_lait_2 = decrementer_prise_lait
    ss_menu_lait_3 = 'reset'


    radio.on()
    radio.config(group=5)


    #################################
    #       Menus principaux        #
    #################################
    

    while dans_menus:
        display.show(menu_actuel)
        repondre_requete_prise_lait()
        
        if button_a.is_pressed():
            transition(menu_actuel, 'disparait')
            transition(menu_suivant,'apparait')
            menu_actuel, menu_suivant = menu_suivant, menu_actuel
            
        if button_b.is_pressed() and menu_actuel == dort:
            radio.on() #-----------------------------------------------------------------------------------------------------------------------------------------?
            send_packet(cle_session, "SOM1", "1")
            dans_menus = False
            dans_ss_menu_sommeil_bebe = True
            
        if button_b.is_pressed() and menu_actuel == lait:
            display.show(compteur_prises_lait)
            sleep(2000)
            display.clear()
            dans_menus = False
            dans_ss_menu_prises_lait = True


    #################################
    #   Sous-menus prise de lait    #
    #################################

    if dans_ss_menu_prises_lait:
        display.show(ss_menu_lait_1)
        sleep(1000)
        
    while dans_ss_menu_prises_lait:
        repondre_requete_prise_lait()
        if button_a.was_pressed():
                display.clear() # -------------------------------------------------------------------------------------------------------------?
                if ss_menu_lait_2 == 'reset':
                    display.scroll("reset")
                    display.show("?")
                else: 
                    display.show(ss_menu_lait_2)
                ss_menu_lait_1, ss_menu_lait_2, ss_menu_lait_3 = ss_menu_lait_2, ss_menu_lait_3, ss_menu_lait_1

        if button_b.is_pressed():
            if  ss_menu_lait_1 == incrementer_prise_lait:
                compteur_prises_lait += 1
                display.show(Image.YES)
                sleep(500)
                display.show(ss_menu_lait_1)

                
            if ss_menu_lait_1 == decrementer_prise_lait and compteur_prises_lait > 0:
                compteur_prises_lait -= 1
                display.show(Image.YES)
                sleep(500)
                display.show(ss_menu_lait_1)

                
            if ss_menu_lait_1 == 'reset' and confirmation_reset():
                compteur_prises_lait = 0
                display.show(ss_menu_lait_1) # ---------------------------------------------------------------------------------------------------------?
                display.show("?")
                    
                
        if pin_logo.is_touched(): # Permet de revenir aux menus principaux
            display.clear()
            dans_menus = True
            dans_ss_menu_prises_lait = False


    #################################
    #   Sous-menus sommeil bébé    #
    #################################


    while dans_ss_menu_sommeil_bebe:
        # sleep(1000) # --------------------------------------------------------------------------------------------------------------------------------?
        message_recu = radio.receive()
        if message_recu != None:
            message_decrypte = receive_packet(message_recu, cle_session)
            type = message_decrypte[0]
            text = message_decrypte[2][4:]
            if type == "SOM2":

                if text == 'tresagite':
                    display.show(image_tres_agite)
                if text == 'agite':
                    display.show(image_agite)        
                if text == 'sommeil':
                    display.show(Image.ASLEEP)

            
        if pin_logo.is_touched(): # Permet de revenir aux menus principaux
            display.clear()
            dans_menus = True
            dans_ss_menu_sommeil_bebe = False
            for i in range(0, 5): # ----------------------------------------------------------------------------------------------------------------?
                send_packet(cle_session, "SOM0", "0")
                sleep(250)
        sleep(1000)














# fonctionnalités supplémentaires

# si sommeil tres agite que faire alarme parent ? chanson bebe ?


# 
# meilleur interface pour meilleut comprehension de l utilisateur

# mot de passe sur micro bit bebe
# 
# sensibilité des mesures sons et mouvements et completer avec chute libre 

# type message - fait
# readme félix
# commentaire code félix
# sensibilté capteurs

# rapport tom
# power point reho
# vidéo nous tous

            












# tester fonctionnement
# scripte vidéo
# readme