"""Centralized translations for all fixed PiControl interface labels.

Keep UI copy here so changing the selected language never requires rebuilding widgets.
"""
from __future__ import annotations

LANGUAGES = ("en", "de", "fr", "it")

# English is the canonical source language. Keys may be German legacy labels while
# the interface is migrated; all visible strings should resolve through this table.
_TRANSLATIONS = {
    "en": {
        "Uhr":"Clock","Regler":"Controls","Einstellungen":"Settings","Herunterfahren":"Power off",
        "Lautstärke":"Volume","Helligkeit":"Brightness","Mikrofon":"Microphone",
        "Stumm – ich höre nicht zu":"Muted – I am not listening","Aktiv – ich höre zu":"Active – listening",
        "Runde":"Lap","Zurücksetzen":"Reset","Start":"Start","Pause":"Pause","Weiter":"Resume",
        "Abbrechen":"Cancel","Wecker hinzufügen":"+ Add alarm","Lege einen Wecker an.\nEr klingelt auf jeder Seite.":"Create an alarm.\nIt will ring on every page.",
        "Wecker bearbeiten":"Edit alarm","Löschen":"Delete","Schlummern 5 Min":"Snooze 5 min","Stopp":"Stop",
        "Neuer Chat":"+ New chat","Aktuell":"Current","Ändern":"Change","Passwort für":"Password for",
        "Verbergen":"Hide","Anzeigen":"Show","Verbinden":"Connect","Suche …":"Searching…","Neu suchen":"Search again",
        "Suche Netzwerke …":"Searching for networks…","Keine Netzwerke gefunden":"No networks found",
        "Verbunden mit":"Connected to","WLAN":"Wi-Fi","Nicht verbunden":"Not connected","Verbinde …":"Connecting…",
        "Verbunden":"Connected","Gespeichert":"Saved","Gesichert":"Secured","Offen":"Open",
        "Antworten vorlesen":"Read responses aloud","RavenAI liest seine Antworten laut vor.":"RavenAI reads its responses aloud.",
        "Stand-by":"Standby","Stand-by nach":"Standby after","ohne Berührung und ohne Sprachbefehl":"without touch or voice input",
        "Alpha-/Beta-Versionen":"Alpha/beta versions","Neueste Testversionen zusätzlich zu Stable anzeigen.":"Also show the latest test releases.",
        "Installierte Version":"Installed version","Nach Updates suchen":"Check for updates","Prüfe …":"Checking…",
        "Sprache von RavenAI":"Interface language","Spracherkennung und Stimme":"Also changes RavenAI language",
        "Herunterfahren":"Power off","Bis bald,":"See you soon,","Ja, jetzt herunterfahren":"Yes, power off now",
        "Schliessen":"Close","Update fehlgeschlagen":"Update failed","PiControl wird aktualisiert":"Updating PiControl",
        "Bitte warten …":"Please wait…","Bitte Raspberry Pi nicht ausschalten.":"Do not turn off the Raspberry Pi.",
        "FEHLT":"MISSING","OK":"OK","GPIO-Bibliothek":"GPIO library","Drehregler Lautstärke":"Volume rotary encoder",
        "Drehregler Helligkeit":"Brightness rotary encoder","Taster SW3 (GPIO 5)":"SW3 button (GPIO 5)",
        "Mikrofon / LED (GPIO 26)":"Microphone / LED (GPIO 26)","Audio-Regler":"Audio control",
        "Display-Helligkeit":"Display brightness","Tippen zum Abbrechen":"Tap to cancel",
        "Profil":"Profile","WLAN":"Wi-Fi","System":"System","Stoppuhr":"Stopwatch","Timer":"Timer","Wecker":"Alarm",
        "Montag":"Monday","Dienstag":"Tuesday","Mittwoch":"Wednesday","Donnerstag":"Thursday","Freitag":"Friday",
        "Samstag":"Saturday","Sonntag":"Sunday","Januar":"January","Februar":"February","März":"March",
        "April":"April","Mai":"May","Juni":"June","Juli":"July","August":"August","September":"September",
        "Oktober":"October","November":"November","Dezember":"December",
        "Sag „Raven“ und stell mir eine Frage":"Say “Raven” and ask me a question",
        "Mit dem Drehknopf änderst du die Lautstärke":"Use the rotary knob to change the volume",
        "Frag mich doch mal nach dem Wetter":"Ask me about the weather",
        "Tippe auf „RavenAI“, um mit mir zu schreiben":"Tap “RavenAI” to chat with me",
        "Nur stabile Vollversionen werden angezeigt.":"Only stable releases are shown.",
        "Alpha- und Beta-Versionen sind jetzt aktiviert.":"Alpha and beta releases are now enabled.",
        "Wichtiges stabiles Update wird automatisch installiert …":"An important stable update will be installed automatically…",
        "Update-Kanal: Testversionen":"Update channel: test releases","Update-Kanal: Stable":"Update channel: stable",
        "Suche nach einer neuen Version …":"Checking for a new version…","Du bist auf dem neuesten Stand.":"You are up to date.",
        "Update verfügbar:":"Update available:","Testversion verfügbar:":"Test release available:",
        "Neue Version gefunden. Update wird vorbereitet ...":"New version found. Preparing update…",
        "Raven wird beendet ...":"Stopping Raven…","Alle geladenen KI-Modelle werden aus dem RAM entfernt ...":"Unloading all AI models from memory…",
        "Das Update-Modul fehlt in picontrol/.":"The update module is missing from picontrol/.",
        "WLAN verbunden:":"Wi-Fi connected:","Helligkeit":"Brightness","Lautstärke":"Volume",
        "RavenAI-Sprache:":"RavenAI language:"
    },
    "de": {},
    "fr": {
        "Uhr":"Horloge","Regler":"Commandes","Einstellungen":"Paramètres","Herunterfahren":"Éteindre",
        "Lautstärke":"Volume","Helligkeit":"Luminosité","Mikrofon":"Microphone","Stumm – ich höre nicht zu":"Muet – je n’écoute pas",
        "Aktiv – ich höre zu":"Actif – j’écoute","Runde":"Tour","Zurücksetzen":"Réinitialiser","Start":"Démarrer",
        "Pause":"Pause","Weiter":"Reprendre","Abbrechen":"Annuler","Wecker hinzufügen":"+ Ajouter une alarme",
        "Wecker bearbeiten":"Modifier l’alarme","Löschen":"Supprimer","Schlummern 5 Min":"Répéter 5 min","Stopp":"Arrêter",
        "Neuer Chat":"+ Nouvelle discussion","Aktuell":"Actuel","Ändern":"Modifier","Passwort für":"Mot de passe pour",
        "Verbergen":"Masquer","Anzeigen":"Afficher","Verbinden":"Connecter","Suche …":"Recherche…","Neu suchen":"Rechercher",
        "Suche Netzwerke …":"Recherche des réseaux…","Keine Netzwerke gefunden":"Aucun réseau trouvé",
        "Verbunden mit":"Connecté à","Nicht verbunden":"Non connecté","Verbinde …":"Connexion…","Verbunden":"Connecté",
        "Gespeichert":"Enregistré","Gesichert":"Sécurisé","Offen":"Ouvert","Antworten vorlesen":"Lire les réponses à voix haute",
        "RavenAI liest seine Antworten laut vor.":"RavenAI lit ses réponses à voix haute.","Stand-by":"Veille",
        "Stand-by nach":"Veille après","ohne Berührung und ohne Sprachbefehl":"sans toucher ni commande vocale",
        "Alpha-/Beta-Versionen":"Versions alpha/bêta","Neueste Testversionen zusätzlich zu Stable anzeigen.":"Afficher aussi les dernières versions de test.",
        "Installierte Version":"Version installée","Nach Updates suchen":"Rechercher des mises à jour","Prüfe …":"Vérification…",
        "Interface language":"Langue de l’interface","Also changes RavenAI language":"Change aussi la langue de RavenAI",
        "Schliessen":"Fermer","Update fehlgeschlagen":"Échec de la mise à jour","PiControl wird aktualisiert":"Mise à jour de PiControl",
        "Bitte warten …":"Veuillez patienter…","Bitte Raspberry Pi nicht ausschalten.":"N’éteignez pas le Raspberry Pi.",
        "FEHLT":"MANQUANT","GPIO-Bibliothek":"Bibliothèque GPIO","Drehregler Lautstärke":"Molette du volume",
        "Drehregler Helligkeit":"Molette de luminosité","Taster SW3 (GPIO 5)":"Bouton SW3 (GPIO 5)",
        "Mikrofon / LED (GPIO 26)":"Microphone / LED (GPIO 26)","Audio-Regler":"Commande audio",
        "Display-Helligkeit":"Luminosité de l’écran","Tippen zum Abbrechen":"Toucher pour annuler",
        "Profil":"Profil","WLAN":"Wi-Fi","System":"Système","Stoppuhr":"Chronomètre","Timer":"Minuteur","Wecker":"Alarme",
        "Montag":"Lundi","Dienstag":"Mardi","Mittwoch":"Mercredi","Donnerstag":"Jeudi","Freitag":"Vendredi",
        "Samstag":"Samedi","Sonntag":"Dimanche","Januar":"Janvier","Februar":"Février","März":"Mars",
        "April":"Avril","Mai":"Mai","Juni":"Juin","Juli":"Juillet","August":"Août","September":"Septembre",
        "Oktober":"Octobre","November":"Novembre","Dezember":"Décembre",
        "Nur stabile Vollversionen werden angezeigt.":"Seules les versions stables sont affichées.",
        "Alpha- und Beta-Versionen sind jetzt aktiviert.":"Les versions alpha et bêta sont activées.",
        "Wichtiges stabiles Update wird automatisch installiert …":"Une mise à jour stable importante sera installée automatiquement…",
        "Update-Kanal: Testversionen":"Canal de mise à jour : versions de test","Update-Kanal: Stable":"Canal de mise à jour : stable",
        "Suche nach einer neuen Version …":"Recherche d’une nouvelle version…","Du bist auf dem neuesten Stand.":"Votre système est à jour.",
        "Update fehlgeschlagen":"Échec de la mise à jour","Neue Version gefunden. Update wird vorbereitet ...":"Nouvelle version trouvée. Préparation…",
        "Verbinden":"Connecter","Abbrechen":"Annuler","Schlummern 5 Min":"Répéter 5 min"
    },
    "it": {
        "Uhr":"Orologio","Regler":"Controlli","Einstellungen":"Impostazioni","Herunterfahren":"Spegni",
        "Lautstärke":"Volume","Helligkeit":"Luminosità","Mikrofon":"Microfono","Stumm – ich höre nicht zu":"Muto – non sto ascoltando",
        "Aktiv – ich höre zu":"Attivo – sto ascoltando","Runde":"Giro","Zurücksetzen":"Azzera","Start":"Avvia",
        "Pause":"Pausa","Weiter":"Riprendi","Abbrechen":"Annulla","Wecker hinzufügen":"+ Aggiungi sveglia",
        "Wecker bearbeiten":"Modifica sveglia","Löschen":"Elimina","Schlummern 5 Min":"Posticipa 5 min","Stopp":"Ferma",
        "Neuer Chat":"+ Nuova chat","Aktuell":"Attuale","Ändern":"Modifica","Passwort für":"Password per",
        "Verbergen":"Nascondi","Anzeigen":"Mostra","Verbinden":"Connetti","Suche …":"Ricerca…","Neu suchen":"Cerca di nuovo",
        "Suche Netzwerke …":"Ricerca reti…","Keine Netzwerke gefunden":"Nessuna rete trovata",
        "Verbunden mit":"Connesso a","Nicht verbunden":"Non connesso","Verbinde …":"Connessione…","Verbunden":"Connesso",
        "Gespeichert":"Salvato","Gesichert":"Protetto","Offen":"Aperto","Antworten vorlesen":"Leggi le risposte ad alta voce",
        "RavenAI liest seine Antworten laut vor.":"RavenAI legge le risposte ad alta voce.","Stand-by":"Stand-by",
        "Stand-by nach":"Stand-by dopo","ohne Berührung und ohne Sprachbefehl":"senza tocco o comando vocale",
        "Alpha-/Beta-Versionen":"Versioni alpha/beta","Neueste Testversionen zusätzlich zu Stable anzeigen.":"Mostra anche le ultime versioni di prova.",
        "Installierte Version":"Versione installata","Nach Updates suchen":"Cerca aggiornamenti","Prüfe …":"Controllo…",
        "Interface language":"Lingua dell’interfaccia","Also changes RavenAI language":"Cambia anche la lingua di RavenAI",
        "Schliessen":"Chiudi","Update fehlgeschlagen":"Aggiornamento non riuscito","PiControl wird aktualisiert":"Aggiornamento di PiControl",
        "Bitte warten …":"Attendere…","Bitte Raspberry Pi nicht ausschalten.":"Non spegnere il Raspberry Pi.",
        "FEHLT":"ASSENTE","GPIO-Bibliothek":"Libreria GPIO","Drehregler Lautstärke":"Manopola del volume",
        "Drehregler Helligkeit":"Manopola della luminosità","Taster SW3 (GPIO 5)":"Pulsante SW3 (GPIO 5)",
        "Mikrofon / LED (GPIO 26)":"Microfono / LED (GPIO 26)","Audio-Regler":"Controllo audio",
        "Display-Helligkeit":"Luminosità display","Tippen zum Abbrechen":"Tocca per annullare",
        "Profil":"Profilo","WLAN":"Wi-Fi","System":"Sistema","Stoppuhr":"Cronometro","Timer":"Timer","Wecker":"Sveglia",
        "Montag":"Lunedì","Dienstag":"Martedì","Mittwoch":"Mercoledì","Donnerstag":"Giovedì","Freitag":"Venerdì",
        "Samstag":"Sabato","Sonntag":"Domenica","Januar":"Gennaio","Februar":"Febbraio","März":"Marzo",
        "April":"Aprile","Mai":"Maggio","Juni":"Giugno","Juli":"Luglio","August":"Agosto","September":"Settembre",
        "Oktober":"Ottobre","November":"Novembre","Dezember":"Dicembre",
        "Nur stabile Vollversionen werden angezeigt.":"Vengono mostrate solo le versioni stabili.",
        "Alpha- und Beta-Versionen sind jetzt aktiviert.":"Le versioni alpha e beta sono ora abilitate.",
        "Wichtiges stabiles Update wird automatisch installiert …":"Un importante aggiornamento stabile verrà installato automaticamente…",
        "Update-Kanal: Testversionen":"Canale aggiornamenti: versioni di prova","Update-Kanal: Stable":"Canale aggiornamenti: stabile",
        "Suche nach einer neuen Version …":"Ricerca di una nuova versione…","Du bist auf dem neuesten Stand.":"Il sistema è aggiornato.",
        "Neue Version gefunden. Update wird vorbereitet ...":"Nuova versione trovata. Preparazione aggiornamento…",
        "Verbinden":"Connetti","Abbrechen":"Annulla","Schlummern 5 Min":"Posticipa 5 min"
    },
}

_TRANSLATIONS["de"].update({
    "Interface language":"Oberflächensprache",
    "Also changes RavenAI language":"Ändert auch die Sprache von RavenAI",
})
_TRANSLATIONS["en"].update({
    "Profil":"Profile","Optionen":"Settings","Aus":"Power","RavenAI":"RavenAI",
    "Einstellungen":"Settings","Herunterfahren":"Power off","Neu":"New","WLAN":"Wi-Fi",
    "Sprache von RavenAI":"Interface language","RavenAI-Sprache:":"RavenAI language:",
    "RavenAI liest seine Antworten laut vor.":"RavenAI reads its responses aloud.",
    "Stand-by nach":"Standby after","ohne Berührung und ohne Sprachbefehl":"without touch or voice input",
    "Bis bald, ":"See you soon, ","Ja, jetzt herunterfahren":"Yes, power off now",
    "Installierte Version  ":"Installed version  ","Runde ":"Lap ","Min":"min",
    "Uhr":"Clock","Regler":"Controls","RavenAI":"RavenAI","Optionen":"Settings","Aus":"Power",
    "Mikrofon":"Microphone","Helligkeit":"Brightness","Lautstärke":"Volume",
    "GPIO-Bibliothek":"GPIO library","Drehregler Lautstärke":"Volume rotary encoder",
    "Drehregler Helligkeit":"Brightness rotary encoder","Taster SW3 (GPIO 5)":"SW3 button (GPIO 5)",
    "Mikrofon / LED (GPIO 26)":"Microphone / LED (GPIO 26)","Audio-Regler":"Audio control",
    "Display-Helligkeit":"Display brightness","Suche Netzwerke …":"Searching for networks…",
    "Keine Netzwerke gefunden":"No networks found","Verbunden mit":"Connected to",
    "Nicht verbunden":"Not connected","Verbinde …":"Connecting…","Verbunden":"Connected",
    "Gespeichert":"Saved","Gesichert":"Secured","Offen":"Open",
    "Antworten vorlesen":"Read responses aloud","Stand-by":"Standby",
    "Alpha-/Beta-Versionen":"Alpha/beta versions",
    "Neueste Testversionen zusätzlich zu Stable anzeigen.":"Also show the latest test releases.",
    "Nach Updates suchen":"Check for updates","Prüfe …":"Checking…",
    "Nur stabile Vollversionen werden angezeigt.":"Only stable releases are shown.",
    "Alpha- und Beta-Versionen sind jetzt aktiviert.":"Alpha and beta releases are now enabled.",
    "Wichtiges Update wird automatisch installiert …":"An important update will be installed automatically…",
    "Update-Kanal: Testversionen":"Update channel: test releases","Update-Kanal: Stable":"Update channel: stable",
    "Suche nach einer neuen Version …":"Checking for a new version…","Du bist auf dem neuesten Stand.":"You are up to date.",
    "Update fehlgeschlagen":"Update failed","Schliessen":"Close",
    "PiControl wird aktualisiert":"Updating PiControl","Bitte warten …":"Please wait…",
    "Bitte Raspberry Pi nicht ausschalten.":"Do not turn off the Raspberry Pi.",
    "FEHLT":"MISSING","OK":"OK","Tippen zum Abbrechen":"Tap to cancel",
})
_TRANSLATIONS["fr"].update({
    "Interface language":"Langue de l’interface","Also changes RavenAI language":"Change aussi la langue de RavenAI",
    "Profil":"Profil","Optionen":"Paramètres","Aus":"Éteindre","RavenAI":"RavenAI",
    "Mikrofon":"Microphone","Stand-by":"Veille","Suche Netzwerke …":"Recherche des réseaux…",
    "Keine Netzwerke gefunden":"Aucun réseau trouvé","Nicht verbunden":"Non connecté",
    "Verbinde …":"Connexion…","Verbunden":"Connecté","Gespeichert":"Enregistré","Gesichert":"Sécurisé",
    "Offen":"Ouvert","Antworten vorlesen":"Lire les réponses à voix haute",
    "Alpha-/Beta-Versionen":"Versions alpha/bêta","Nach Updates suchen":"Rechercher des mises à jour",
    "Update fehlgeschlagen":"Échec de la mise à jour","Schliessen":"Fermer",
    "PiControl wird aktualisiert":"Mise à jour de PiControl","Bitte warten …":"Veuillez patienter…",
    "Bitte Raspberry Pi nicht ausschalten.":"N’éteignez pas le Raspberry Pi.",
    "Tippen zum Abbrechen":"Toucher pour annuler",
})
_TRANSLATIONS["it"].update({
    "Interface language":"Lingua dell’interfaccia","Also changes RavenAI language":"Cambia anche la lingua di RavenAI",
    "Profil":"Profilo","Optionen":"Impostazioni","Aus":"Spegni","RavenAI":"RavenAI",
    "Mikrofon":"Microfono","Stand-by":"Stand-by","Suche Netzwerke …":"Ricerca reti…",
    "Keine Netzwerke gefunden":"Nessuna rete trovata","Nicht verbunden":"Non connesso",
    "Verbinde …":"Connessione…","Verbunden":"Connesso","Gespeichert":"Salvato","Gesichert":"Protetto",
    "Offen":"Aperto","Antworten vorlesen":"Leggi le risposte ad alta voce",
    "Alpha-/Beta-Versionen":"Versioni alpha/beta","Nach Updates suchen":"Cerca aggiornamenti",
    "Update fehlgeschlagen":"Aggiornamento non riuscito","Schliessen":"Chiudi",
    "PiControl wird aktualisiert":"Aggiornamento di PiControl","Bitte warten …":"Attendere…",
    "Bitte Raspberry Pi nicht ausschalten.":"Non spegnere il Raspberry Pi.",
    "Tippen zum Abbrechen":"Tocca per annullare",
})

# German source strings are already correct; add common runtime fragments here.

_TRANSLATIONS["en"].update({
    "Speichern":"Save","Täglich":"Every day","Pausiert":"Paused","Ende ":"Ends ",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.":"This is how the clock greets you and how RavenAI addresses you.",
    "RavenAI hört zu":"RavenAI is listening","RavenAI ist beschäftigt":"RavenAI is busy",
    "RavenAI lädt …":"RavenAI is loading…","Nicht installiert: ollama pull ":"Not installed: ollama pull ",
    "Der Timer ist pausiert.":"The timer is paused.","Der Timer ist nicht pausiert.":"The timer is not paused.",
    "Der Timer kann höchstens 99 Minuten laufen.":"The timer can run for up to 99 minutes.",
    "Der Timer läuft weiter.":"The timer is still running.","Die Stoppuhr läuft gerade nicht.":"The stopwatch is not running.",
    "Die Stoppuhr läuft schon.":"The stopwatch is already running.","Diesen Wecker gibt es nicht.":"That alarm does not exist.",
    "Du hast keinen Wecker gestellt.":"You have not set an alarm.","Es ist kein Wecker eingeschaltet.":"No alarm is enabled.",
    "Es läuft gerade kein Timer.":"No timer is currently running.","Du hast schon drei Wecker. Lösche zuerst einen.":"You already have three alarms. Delete one first.",
    "Alle Wecker wurden":"All alarms were","Der Wecker wurde":"The alarm was","Timer abgelaufen":"Timer finished",
    "Timer pausiert.":"Timer paused.","Timer abgebrochen.":"Timer cancelled.","Stoppuhr zurückgesetzt.":"Stopwatch reset.",
    "Zurücksetzen":"Reset","Erzähl mir etwas Spannendes":"Tell me something interesting",
    "Welchen Wecker meinst du? Sag die Uhrzeit dazu.":"Which alarm do you mean? Tell me the time.",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.":"RavenAI will look up the weather for that. For abroad: “Paris, FR”.",
    "Du: ":"You: ","Bitte warten …":"Please wait…","Suche …":"Searching…"
})
_TRANSLATIONS["fr"].update({
    "Speichern":"Enregistrer","Täglich":"Tous les jours","Pausiert":"En pause","Ende ":"Fin ",
    "RavenAI hört zu":"RavenAI écoute","RavenAI ist beschäftigt":"RavenAI est occupé",
    "RavenAI lädt …":"RavenAI charge…","Nicht installiert: ollama pull ":"Non installé : ollama pull ",
    "Der Timer ist pausiert.":"Le minuteur est en pause.","Der Timer ist nicht pausiert.":"Le minuteur n’est pas en pause.",
    "Der Timer kann höchstens 99 Minuten laufen.":"Le minuteur peut durer au maximum 99 minutes.",
    "Der Timer läuft weiter.":"Le minuteur continue.","Die Stoppuhr läuft gerade nicht.":"Le chronomètre ne tourne pas.",
    "Die Stoppuhr läuft schon.":"Le chronomètre tourne déjà.","Diesen Wecker gibt es nicht.":"Cette alarme n’existe pas.",
    "Du hast keinen Wecker gestellt.":"Vous n’avez pas réglé d’alarme.","Es ist kein Wecker eingeschaltet.":"Aucune alarme n’est activée.",
    "Es läuft gerade kein Timer.":"Aucun minuteur n’est en cours.","Speichern":"Enregistrer","Du: ":"Vous : "
})
_TRANSLATIONS["it"].update({
    "Speichern":"Salva","Täglich":"Ogni giorno","Pausiert":"In pausa","Ende ":"Fine ",
    "RavenAI hört zu":"RavenAI sta ascoltando","RavenAI ist beschäftigt":"RavenAI è occupato",
    "RavenAI lädt …":"RavenAI si sta caricando…","Nicht installiert: ollama pull ":"Non installato: ollama pull ",
    "Der Timer ist pausiert.":"Il timer è in pausa.","Der Timer ist nicht pausiert.":"Il timer non è in pausa.",
    "Der Timer kann höchstens 99 Minuten laufen.":"Il timer può durare al massimo 99 minuti.",
    "Der Timer läuft weiter.":"Il timer continua.","Die Stoppuhr läuft gerade nicht.":"Il cronometro non è in funzione.",
    "Die Stoppuhr läuft schon.":"Il cronometro è già in funzione.","Diesen Wecker gibt es nicht.":"Questa sveglia non esiste.",
    "Du hast keinen Wecker gestellt.":"Non hai impostato una sveglia.","Es ist kein Wecker eingeschaltet.":"Nessuna sveglia è attiva.",
    "Es läuft gerade kein Timer.":"Nessun timer è in esecuzione.","Du: ":"Tu: "
})


_TRANSLATIONS["en"].update({
    "+  Wecker hinzufügen":"+  Add alarm","+  Neuer Chat":"+  New chat",
    "Hello {name}! I am Raven. Say “Raven” or type your question.":"Hello {name}! I am Raven. Say “Raven” or type your question.",
})
_TRANSLATIONS["de"].update({
    "Hello {name}! I am Raven. Say “Raven” or type your question.":"Hallo {name}! Ich bin Raven. Sag „Raven“ oder tippe deine Frage.",
})
_TRANSLATIONS["fr"].update({
    "+  Wecker hinzufügen":"+  Ajouter une alarme","+  Neuer Chat":"+  Nouvelle discussion",
    "Hello {name}! I am Raven. Say “Raven” or type your question.":"Bonjour {name} ! Je suis Raven. Dites « Raven » ou saisissez votre question.",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.":"Voici comment l’horloge vous salue et comment RavenAI s’adresse à vous.",
})
_TRANSLATIONS["it"].update({
    "+  Wecker hinzufügen":"+  Aggiungi sveglia","+  Neuer Chat":"+  Nuova chat",
    "Hello {name}! I am Raven. Say “Raven” or type your question.":"Ciao {name}! Sono Raven. Di’ «Raven» oppure scrivi la tua domanda.",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.":"Ecco come ti saluta l’orologio e come ti chiama RavenAI.",
})


_TRANSLATIONS["en"].update({
    "Gute Nacht":"Good night","Guten Morgen":"Good morning","Guten Tag":"Hello","Guten Abend":"Good evening",
    "Mo":"Mon","Di":"Tue","Mi":"Wed","Do":"Thu","Fr":"Fri","Sa":"Sat","So":"Sun",
    "Mo–Fr":"Mon–Fri","Wochenende":"Weekend","Einmalig":"Once","Stumm":"Muted","Aktiv":"Active",
    "Optionen":"Settings","Bis bald, ":"See you soon, ",
    "See you soon, {name}! RavenAI will wait until you start it again.":"See you soon, {name}! RavenAI will wait until you start it again.",
})
_TRANSLATIONS["de"].update({
    "See you soon, {name}! RavenAI will wait until you start it again.":"Bis bald, {name}! RavenAI wartet, bis du ihn wieder startest.",
})
_TRANSLATIONS["fr"].update({
    "Gute Nacht":"Bonne nuit","Guten Morgen":"Bonjour","Guten Tag":"Bonjour","Guten Abend":"Bonsoir",
    "Mo":"Lun","Di":"Mar","Mi":"Mer","Do":"Jeu","Fr":"Ven","Sa":"Sam","So":"Dim",
    "Mo–Fr":"Lun–Ven","Wochenende":"Week-end","Einmalig":"Une fois","Stumm":"Muet","Aktiv":"Actif",
    "Optionen":"Paramètres","See you soon, {name}! RavenAI will wait until you start it again.":"À bientôt, {name} ! RavenAI attendra votre prochain démarrage.",
})
_TRANSLATIONS["it"].update({
    "Gute Nacht":"Buona notte","Guten Morgen":"Buongiorno","Guten Tag":"Buongiorno","Guten Abend":"Buonasera",
    "Mo":"Lun","Di":"Mar","Mi":"Mer","Do":"Gio","Fr":"Ven","Sa":"Sab","So":"Dom",
    "Mo–Fr":"Lun–Ven","Wochenende":"Fine settimana","Einmalig":"Una volta","Stumm":"Muto","Aktiv":"Attivo",
    "Optionen":"Impostazioni","See you soon, {name}! RavenAI will wait until you start it again.":"A presto, {name}! RavenAI attenderà il tuo prossimo avvio.",
})


_TRANSLATIONS["en"].update({
    "Gute Nacht":"Good night","Guten Morgen":"Good morning","Guten Tag":"Hello","Guten Abend":"Good evening",
    "Minuten":"Minutes","Sekunden":"Seconds","Stumm":"Muted","Aktiv":"Active",
    "Mo–Fr":"Mon–Fri","Einmalig":"Once","Wochenende":"Weekend","Runde ":"Lap ",
    "Passwort: mindestens 8 Zeichen":"Password: at least 8 characters",
    "RavenAI-Sprache: ":"RavenAI language: ","Dein Name":"Your name",
})
_TRANSLATIONS["fr"].update({
    "Gute Nacht":"Bonne nuit","Guten Morgen":"Bonjour","Guten Tag":"Bonjour","Guten Abend":"Bonsoir",
    "Minuten":"Minutes","Sekunden":"Secondes","Stumm":"Muet","Aktiv":"Actif",
    "Mo–Fr":"Lun–Ven","Einmalig":"Une fois","Wochenende":"Week-end","Runde ":"Tour ",
    "Passwort: mindestens 8 Zeichen":"Mot de passe : 8 caractères minimum",
    "RavenAI-Sprache: ":"Langue de RavenAI : ","Dein Name":"Votre nom",
})
_TRANSLATIONS["it"].update({
    "Gute Nacht":"Buona notte","Guten Morgen":"Buongiorno","Guten Tag":"Buongiorno","Guten Abend":"Buonasera",
    "Minuten":"Minuti","Sekunden":"Secondi","Stumm":"Muto","Aktiv":"Attivo",
    "Mo–Fr":"Lun–Ven","Einmalig":"Una volta","Wochenende":"Fine settimana","Runde ":"Giro ",
    "Passwort: mindestens 8 Zeichen":"Password: almeno 8 caratteri",
    "RavenAI-Sprache: ":"Lingua di RavenAI: ","Dein Name":"Il tuo nome",
})


_TRANSLATIONS["en"].update({
    "Dein Name":"Your name","Wetter-Standort":"Weather location",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.":"RavenAI uses this location to retrieve the weather. For another country: “Paris, FR”.",
})
_TRANSLATIONS["fr"].update({
    "Dein Name":"Votre nom","Wetter-Standort":"Lieu météo",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.":"RavenAI utilise ce lieu pour obtenir la météo. Pour l’étranger : « Paris, FR ».",
})
_TRANSLATIONS["it"].update({
    "Dein Name":"Il tuo nome","Wetter-Standort":"Località meteo",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.":"RavenAI usa questa località per ottenere il meteo. Per l’estero: «Paris, FR».",
})


_TRANSLATIONS["en"].update({
    "nmcli ist nicht installiert":"nmcli is not installed","Keine Berechtigung für WLAN-Änderungen":"No permission to change Wi-Fi",
    "Passwort falsch?":"Incorrect password?","Netzwerk nicht erreichbar":"Network unreachable",
    "Zeitüberschreitung":"Timed out","Kein WLAN-Adapter gefunden":"No Wi-Fi adapter found",
    "Verbindung fehlgeschlagen":"Connection failed","Verbindung zu GitHub wird hergestellt …":"Connecting to GitHub…",
    "Neue Programmdateien werden heruntergeladen …":"Downloading new program files…",
    "Programmdateien werden heruntergeladen …":"Downloading program files…","Archiv wird geprüft …":"Verifying archive…",
    "Sicherung wird erstellt …":"Creating backup…","Programmdateien werden aktualisiert …":"Updating program files…",
    "Update installiert. PiControl startet neu …":"Update installed. PiControl is restarting…",
})
_TRANSLATIONS["fr"].update({
    "nmcli ist nicht installiert":"nmcli n’est pas installé","Keine Berechtigung für WLAN-Änderungen":"Aucune autorisation pour modifier le Wi-Fi",
    "Passwort falsch?":"Mot de passe incorrect ?","Netzwerk nicht erreichbar":"Réseau inaccessible",
    "Zeitüberschreitung":"Délai dépassé","Kein WLAN-Adapter gefunden":"Aucun adaptateur Wi-Fi trouvé",
    "Verbindung fehlgeschlagen":"Échec de la connexion","Verbindung zu GitHub wird hergestellt …":"Connexion à GitHub…",
    "Neue Programmdateien werden heruntergeladen …":"Téléchargement des nouveaux fichiers…",
    "Programmdateien werden heruntergeladen …":"Téléchargement des fichiers…","Archiv wird geprüft …":"Vérification de l’archive…",
    "Sicherung wird erstellt …":"Création de la sauvegarde…","Programmdateien werden aktualisiert …":"Mise à jour des fichiers…",
    "Update installiert. PiControl startet neu …":"Mise à jour installée. Redémarrage de PiControl…",
})
_TRANSLATIONS["it"].update({
    "nmcli ist nicht installiert":"nmcli non è installato","Keine Berechtigung für WLAN-Änderungen":"Nessuna autorizzazione per modificare il Wi-Fi",
    "Passwort falsch?":"Password errata?","Netzwerk nicht erreichbar":"Rete non raggiungibile",
    "Zeitüberschreitung":"Tempo scaduto","Kein WLAN-Adapter gefunden":"Nessun adattatore Wi-Fi trovato",
    "Verbindung fehlgeschlagen":"Connessione non riuscita","Verbindung zu GitHub wird hergestellt …":"Connessione a GitHub…",
    "Neue Programmdateien werden heruntergeladen …":"Download dei nuovi file…",
    "Programmdateien werden heruntergeladen …":"Download dei file…","Archiv wird geprüft …":"Verifica dell’archivio…",
    "Sicherung wird erstellt …":"Creazione del backup…","Programmdateien werden aktualisiert …":"Aggiornamento dei file…",
    "Update installiert. PiControl startet neu …":"Aggiornamento installato. Riavvio di PiControl…",
})


_TRANSLATIONS["en"].update({
    "Wetter- und Suchstandort":"Weather and search location",
    "Wird auch für ÖV- und Ladesäulen-Suchen verwendet. Ausland: „Paris, FR“.":"Also used as the default location for public transport and charging-station searches. For another country: “Paris, FR”.",
})
_TRANSLATIONS["fr"].update({
    "Wetter- und Suchstandort":"Lieu météo et de recherche",
    "Wird auch für ÖV- und Ladesäulen-Suchen verwendet. Ausland: „Paris, FR“.":"Également utilisé par défaut pour les recherches de transports publics et de bornes de recharge. Pour l’étranger : « Paris, FR ».",
})
_TRANSLATIONS["it"].update({
    "Wetter- und Suchstandort":"Località meteo e di ricerca",
    "Wird auch für ÖV- und Ladesäulen-Suchen verwendet. Ausland: „Paris, FR“.":"Usata anche come località predefinita per cercare trasporti pubblici e stazioni di ricarica. Per l’estero: «Paris, FR».",
})

def translate(text, language="en"):
    value = str(text)
    lang = language if language in LANGUAGES else "en"
    table = _TRANSLATIONS.get(lang, {})
    if value in table:
        return table[value]
    # Translate common formatted labels without touching user-entered text.
    for source, target in table.items():
        if source.endswith(" ") and value.startswith(source):
            return target + value[len(source):]
    for source, target in (
        ("WLAN verbunden: ", "Wi-Fi connected: "),
        ("RavenAI-Sprache: ", "RavenAI language: "),
        ("Helligkeit  ", "Brightness  "),
        ("Lautstärke  ", "Volume  "),
        ("Passwort für ", "Password for "),
        ("Installierte Version  ", "Installed version  "),
        ("Bis bald, ", "See you soon, "),
    ):
        if value.startswith(source):
            return target + value[len(source):]
    return value


# Expanded interface catalogue: clock, hints, alarms, chat suggestions and settings.
_TRANSLATIONS["de"].update({
    "Software updates": "Software-Updates",
    "Installed version": "Installierte Version",
    "Check for updates": "Nach Updates suchen",
    "Checking…": "Prüfe …",
    "No update check has run yet.": "Noch keine Update-Prüfung durchgeführt.",
    "Shows the clock when the screen is not used.": "Zeigt die Uhr, wenn der Bildschirm nicht benutzt wird.",
    "Update installed.": "Update installiert.",
    "WLAN": "WLAN",
    "Controls": "Regler",
})
_TRANSLATIONS["en"].update({
    "Dein Name": "Your name", "Wetter-Standort": "Weather location",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.": "This is how the clock greets you and how RavenAI addresses you.",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.": "RavenAI uses this location to look up the weather. For another country, use “Paris, FR”.",
    "Sag „Raven“ und stell mir eine Frage": "Say “Raven” and ask me a question",
    "Mit dem Drehknopf änderst du die Lautstärke": "Use the rotary knob to change the volume",
    "Frag mich doch mal nach dem Wetter": "Ask me about the weather",
    "Tippe auf „RavenAI“, um mit mir zu schreiben": "Tap “RavenAI” to chat with me",
    "Wie ist das Wetter?": "What's the weather like?",
    "Was kannst du?": "What can you do?",
    "Erzähl mir etwas Spannendes": "Tell me something interesting",
    "Software updates": "Software updates",
    "Installed version": "Installed version",
    "Check for updates": "Check for updates",
    "Checking…": "Checking…",
    "No update check has run yet.": "No update check has run yet.",
    "Shows the clock when the screen is not used.": "Show the clock when the screen is not in use.",
    "Lege einen Wecker an.\nEr klingelt auf jeder Seite.": "Create an alarm.\nIt will ring on every page.",
    "RavenAI liest seine Antworten laut vor.": "RavenAI reads its responses aloud.",
    "Drehregler Lautstärke": "Volume rotary encoder",
    "Drehregler Helligkeit": "Brightness rotary encoder",
    "Taster SW3 (GPIO 5)": "SW3 button (GPIO 5)",
    "Mikrofon / LED (GPIO 26)": "Microphone / LED (GPIO 26)",
    "Audio-Regler": "Audio control",
    "Display-Helligkeit": "Display brightness",
    "Verbindung fehlgeschlagen": "Connection failed",
    "RavenAI ist gerade nicht bereit": "RavenAI is not ready yet",
    "Passwort für ": "Password for ",
    "Installierte Version  ": "Installed version  ",
    "WLAN verbunden: ": "Wi-Fi connected: ",
    "RavenAI-Sprache: ": "RavenAI language: ",
    "Helligkeit  ": "Brightness  ",
    "Lautstärke  ": "Volume  ",
    "Am schnellsten · Qwen2.5:1.5b": "Fastest · Qwen2.5:1.5b",
    "Ausgewogen · Gemma2:2b": "Balanced · Gemma2:2b",
    "Am stärksten · Qwen3.5:2b": "Most capable · Qwen3.5:2b",
    "Gute Nacht": "Good night", "Guten Morgen": "Good morning",
    "Guten Tag": "Hello", "Guten Abend": "Good evening",
    "Montag": "Monday", "Dienstag": "Tuesday", "Mittwoch": "Wednesday",
    "Donnerstag": "Thursday", "Freitag": "Friday", "Samstag": "Saturday", "Sonntag": "Sunday",
    "Januar": "January", "Februar": "February", "März": "March", "April": "April",
    "Mai": "May", "Juni": "June", "Juli": "July", "August": "August",
    "September": "September", "Oktober": "October", "November": "November", "Dezember": "December",
    "Mo": "Mon", "Di": "Tue", "Mi": "Wed", "Do": "Thu", "Fr": "Fri", "Sa": "Sat", "So": "Sun",
    "Lege einen Wecker an.": "Create an alarm.",
    "Er klingelt auf jeder Seite.": "It will ring on every page.",
    "Profil": "Profile", "System": "System", "Stand-by nach": "Standby after",
    "ohne Berührung und ohne Sprachbefehl": "without touch or voice input",
})
_TRANSLATIONS["fr"].update({
    "Dein Name": "Votre nom", "Wetter-Standort": "Lieu météo",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.": "Voici comment l’horloge vous salue et comment RavenAI s’adresse à vous.",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.": "RavenAI utilise ce lieu pour consulter la météo. Pour l’étranger, indiquez « Paris, FR ».",
    "Sag „Raven“ und stell mir eine Frage": "Dites « Raven » et posez-moi une question",
    "Mit dem Drehknopf änderst du die Lautstärke": "La molette permet de régler le volume",
    "Frag mich doch mal nach dem Wetter": "Demandez-moi la météo",
    "Tippe auf „RavenAI“, um mit mir zu schreiben": "Touchez « RavenAI » pour discuter avec moi",
    "Wie ist das Wetter?": "Quel temps fait-il ?",
    "Was kannst du?": "Que sais-tu faire ?",
    "Erzähl mir etwas Spannendes": "Raconte-moi quelque chose d’intéressant",
    "Software updates": "Mises à jour logicielles",
    "Installed version": "Version installée",
    "Check for updates": "Rechercher des mises à jour",
    "Checking…": "Vérification…",
    "No update check has run yet.": "Aucune recherche de mise à jour effectuée.",
    "Shows the clock when the screen is not used.": "Afficher l’horloge lorsque l’écran n’est pas utilisé.",
    "Lege einen Wecker an.\nEr klingelt auf jeder Seite.": "Créez une alarme.\nElle sonnera sur chaque page.",
    "RavenAI liest seine Antworten laut vor.": "RavenAI lit ses réponses à voix haute.",
    "Passwort für ": "Mot de passe pour ",
    "Installierte Version  ": "Version installée  ",
    "WLAN verbunden: ": "Wi-Fi connecté : ",
    "RavenAI-Sprache: ": "Langue de RavenAI : ",
    "Helligkeit  ": "Luminosité  ", "Lautstärke  ": "Volume  ",
    "Am schnellsten · Qwen2.5:1.5b": "Le plus rapide · Qwen2.5:1.5b",
    "Ausgewogen · Gemma2:2b": "Équilibré · Gemma2:2b",
    "Am stärksten · Qwen3.5:2b": "Le plus performant · Qwen3.5:2b",
    "Gute Nacht": "Bonne nuit", "Guten Morgen": "Bonjour",
    "Guten Tag": "Bonjour", "Guten Abend": "Bonsoir",
    "Montag": "lundi", "Dienstag": "mardi", "Mittwoch": "mercredi",
    "Donnerstag": "jeudi", "Freitag": "vendredi", "Samstag": "samedi", "Sonntag": "dimanche",
    "Januar": "janvier", "Februar": "février", "März": "mars", "April": "avril",
    "Mai": "mai", "Juni": "juin", "Juli": "juillet", "August": "août",
    "September": "septembre", "Oktober": "octobre", "November": "novembre", "Dezember": "décembre",
    "Mo": "Lun", "Di": "Mar", "Mi": "Mer", "Do": "Jeu", "Fr": "Ven", "Sa": "Sam", "So": "Dim",
    "Profil": "Profil", "System": "Système", "Stand-by nach": "Veille après",
    "ohne Berührung und ohne Sprachbefehl": "sans toucher ni commande vocale",
})
_TRANSLATIONS["it"].update({
    "Dein Name": "Il tuo nome", "Wetter-Standort": "Località meteo",
    "So begrüßt dich die Uhr, und so spricht dich RavenAI an.": "Ecco come ti saluta l’orologio e come ti chiama RavenAI.",
    "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.": "RavenAI usa questa località per consultare il meteo. Per l’estero, inserisci «Paris, FR».",
    "Sag „Raven“ und stell mir eine Frage": "Di’ «Raven» e fammi una domanda",
    "Mit dem Drehknopf änderst du die Lautstärke": "Usa la manopola per regolare il volume",
    "Frag mich doch mal nach dem Wetter": "Chiedimi che tempo fa",
    "Tippe auf „RavenAI“, um mit mir zu schreiben": "Tocca «RavenAI» per chattare con me",
    "Wie ist das Wetter?": "Che tempo fa?",
    "Was kannst du?": "Cosa sai fare?",
    "Erzähl mir etwas Spannendes": "Raccontami qualcosa di interessante",
    "Software updates": "Aggiornamenti software",
    "Installed version": "Versione installata",
    "Check for updates": "Cerca aggiornamenti",
    "Checking…": "Controllo…",
    "No update check has run yet.": "Non è ancora stata controllata la presenza di aggiornamenti.",
    "Shows the clock when the screen is not used.": "Mostra l’orologio quando lo schermo non viene utilizzato.",
    "Lege einen Wecker an.\nEr klingelt auf jeder Seite.": "Crea una sveglia.\nSuonerà in ogni schermata.",
    "RavenAI liest seine Antworten laut vor.": "RavenAI legge le risposte ad alta voce.",
    "Passwort für ": "Password per ",
    "Installierte Version  ": "Versione installata  ",
    "WLAN verbunden: ": "Wi-Fi connesso: ",
    "RavenAI-Sprache: ": "Lingua di RavenAI: ",
    "Helligkeit  ": "Luminosità  ", "Lautstärke  ": "Volume  ",
    "Am schnellsten · Qwen2.5:1.5b": "Il più veloce · Qwen2.5:1.5b",
    "Ausgewogen · Gemma2:2b": "Bilanciato · Gemma2:2b",
    "Am stärksten · Qwen3.5:2b": "Il più potente · Qwen3.5:2b",
    "Gute Nacht": "Buona notte", "Guten Morgen": "Buongiorno",
    "Guten Tag": "Buongiorno", "Guten Abend": "Buonasera",
    "Montag": "lunedì", "Dienstag": "martedì", "Mittwoch": "mercoledì",
    "Donnerstag": "giovedì", "Freitag": "venerdì", "Samstag": "sabato", "Sonntag": "domenica",
    "Januar": "gennaio", "Februar": "febbraio", "März": "marzo", "April": "aprile",
    "Mai": "maggio", "Juni": "giugno", "Juli": "luglio", "August": "agosto",
    "September": "settembre", "Oktober": "ottobre", "November": "novembre", "Dezember": "dicembre",
    "Mo": "Lun", "Di": "Mar", "Mi": "Mer", "Do": "Gio", "Fr": "Ven", "Sa": "Sab", "So": "Dom",
    "Profil": "Profilo", "System": "Sistema", "Stand-by nach": "Stand-by dopo",
    "ohne Berührung und ohne Sprachbefehl": "senza tocco o comando vocale",
})

# Additional fixed status and command responses used by the interface.
_TRANSLATIONS["en"].update({
    "Stoppuhr gestartet.": "Stopwatch started.",
    "Die Stoppuhr läuft gerade nicht.": "The stopwatch is not running.",
    "Gestoppt.": "Stopped.",
    "Stoppuhr zurückgesetzt.": "Stopwatch reset.",
    "Die Stoppuhr steht auf null.": "The stopwatch is at zero.",
    "Die Stoppuhr läuft schon.": "The stopwatch is already running.",
    "Stoppuhr läuft.": "Stopwatch is running.",
    "Timer abgebrochen.": "Timer cancelled.",
    "Der Timer ist nicht pausiert.": "The timer is not paused.",
    "Der Timer ist pausiert.": "The timer is paused.",
    "Der Timer läuft weiter.": "The timer is still running.",
    "Diesen Wecker gibt es nicht.": "That alarm does not exist.",
    "Es ist kein Wecker eingeschaltet.": "No alarm is enabled.",
    "Du hast schon drei Wecker. Lösche zuerst einen.": "You already have three alarms. Delete one first.",
    "Heute ": "Today ", "Gestern ": "Yesterday ",
    "RavenAI denkt nach …": "RavenAI is thinking…",
    "RavenAI spricht": "RavenAI is speaking",
    "RavenAI ist beschäftigt": "RavenAI is busy",
    "RavenAI ist gerade nicht bereit": "RavenAI is not ready yet",
    "Ich konnte das Wetter gerade nicht abrufen.": "I could not retrieve the weather just now.",
    "Dieses Modell ist noch nicht installiert.": "This model is not installed yet.",
    "Ich kann mein Sprachmodell gerade nicht erreichen.": "I cannot reach my language model right now.",
    "Das hat leider nicht geklappt.": "Unfortunately, that did not work.",
})
_TRANSLATIONS["fr"].update({
    "Stoppuhr gestartet.": "Chronomètre démarré.",
    "Die Stoppuhr läuft gerade nicht.": "Le chronomètre ne tourne pas.",
    "Gestoppt.": "Arrêté.",
    "Stoppuhr zurückgesetzt.": "Chronomètre réinitialisé.",
    "Die Stoppuhr steht auf null.": "Le chronomètre est à zéro.",
    "Die Stoppuhr läuft schon.": "Le chronomètre tourne déjà.",
    "Stoppuhr läuft.": "Le chronomètre est en marche.",
    "Timer abgebrochen.": "Minuteur annulé.",
    "Der Timer ist nicht pausiert.": "Le minuteur n’est pas en pause.",
    "Der Timer ist pausiert.": "Le minuteur est en pause.",
    "Der Timer läuft weiter.": "Le minuteur continue.",
    "Diesen Wecker gibt es nicht.": "Cette alarme n’existe pas.",
    "Es ist kein Wecker eingeschaltet.": "Aucune alarme n’est activée.",
    "Du hast schon drei Wecker. Lösche zuerst einen.": "Vous avez déjà trois alarmes. Supprimez-en une d’abord.",
    "Heute ": "Aujourd’hui ", "Gestern ": "Hier ",
    "RavenAI denkt nach …": "RavenAI réfléchit…",
    "RavenAI spricht": "RavenAI parle",
    "RavenAI ist beschäftigt": "RavenAI est occupé",
    "RavenAI ist gerade nicht bereit": "RavenAI n’est pas encore prêt",
    "Ich konnte das Wetter gerade nicht abrufen.": "Je n’ai pas pu récupérer la météo.",
    "Dieses Modell ist noch nicht installiert.": "Ce modèle n’est pas encore installé.",
    "Ich kann mein Sprachmodell gerade nicht erreichen.": "Je ne peux pas joindre mon modèle linguistique pour le moment.",
    "Das hat leider nicht geklappt.": "Cela n’a malheureusement pas fonctionné.",
})
_TRANSLATIONS["it"].update({
    "Stoppuhr gestartet.": "Cronometro avviato.",
    "Die Stoppuhr läuft gerade nicht.": "Il cronometro non è in funzione.",
    "Gestoppt.": "Fermato.",
    "Stoppuhr zurückgesetzt.": "Cronometro azzerato.",
    "Die Stoppuhr steht auf null.": "Il cronometro è a zero.",
    "Die Stoppuhr läuft schon.": "Il cronometro è già in funzione.",
    "Stoppuhr läuft.": "Cronometro in funzione.",
    "Timer abgebrochen.": "Timer annullato.",
    "Der Timer ist nicht pausiert.": "Il timer non è in pausa.",
    "Der Timer ist pausiert.": "Il timer è in pausa.",
    "Der Timer läuft weiter.": "Il timer continua.",
    "Diesen Wecker gibt es nicht.": "Questa sveglia non esiste.",
    "Es ist kein Wecker eingeschaltet.": "Nessuna sveglia è attiva.",
    "Du hast schon drei Wecker. Lösche zuerst einen.": "Hai già tre sveglie. Eliminane prima una.",
    "Heute ": "Oggi ", "Gestern ": "Ieri ",
    "RavenAI denkt nach …": "RavenAI sta pensando…",
    "RavenAI spricht": "RavenAI sta parlando",
    "RavenAI ist beschäftigt": "RavenAI è occupato",
    "RavenAI ist gerade nicht bereit": "RavenAI non è ancora pronto",
    "Ich konnte das Wetter gerade nicht abrufen.": "Non sono riuscito a recuperare il meteo.",
    "Dieses Modell ist noch nicht installiert.": "Questo modello non è ancora installato.",
    "Ich kann mein Sprachmodell gerade nicht erreichen.": "Non riesco a raggiungere il mio modello linguistico in questo momento.",
    "Das hat leider nicht geklappt.": "Purtroppo non ha funzionato.",
})

_TRANSLATIONS["en"].update({
    "Minute": "Minute", "Minuten": "Minutes",
    "Sekunde": "Second", "Sekunden": "Seconds",
})
_TRANSLATIONS["fr"].update({
    "Minute": "minute", "Minuten": "minutes",
    "Sekunde": "seconde", "Sekunden": "secondes",
})
_TRANSLATIONS["it"].update({
    "Minute": "minuto", "Minuten": "minuti",
    "Sekunde": "secondo", "Sekunden": "secondi",
})
