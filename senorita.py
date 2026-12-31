# SECTION 1: IMPORTS, INITIALIZATION, AND SHARED SETTINGS
#assiatant name senorita

from datetime import datetime,timedelta
from urllib.parse import quote
from memory.memory import save_conversation
from memory.memory import debug_conversations
from memory.memory import get_all_conversations
from voice_input import listen

# task section-----
from memory.memory import initialize_memory
import io
from contextlib import redirect_stdout

initialize_memory()




# features section
import uuid
import string
import os
import random
import time
import webbrowser
import subprocess
import os
import pyttsx3
import requests
import asyncio
import os
import random
import string
import subprocess
import tempfile
import webbrowser

import edge_tts
import psutil
from playsound3 import playsound
from memory.memory import initialize_memory, initialize_conversation_history
users = "BOSS"



# Script wale folder ka exact path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOTES_FILE = os.path.join(BASE_DIR, "notes.txt")

CHAT_ID_FILE = "current_chat_id.txt"
if os.path.exists(CHAT_ID_FILE):
    with open(CHAT_ID_FILE,"r") as file:
        current_conversation_id = file.read().strip()

    if not current_conversation_id:
        current_conversation_id = str(uuid.uuid4())
else:
    current_conversation_id = str(uuid.uuid4())

with open(CHAT_ID_FILE,"w") as file:
    file.write(current_conversation_id)

print("Current Chat ID:", current_conversation_id)


# array s
lines = [
    "IF YOU TRY YOU FAIL \n TRY AGAIN , FAIL AGAIN \n FAIL BETTER \n THIS IS YOUR STORY NO ONE CAN WRITE IT EXCEPT YOU.",
    "ONCE A WISE MAN SAID IF YOU ARE BREATHING THEN DEFEAT IS A LIE.\n",
    "EVER DAY YOU WAKE \n AND YOU THINK IS A COINCIDENCE \n IS NOT A COINCIDENCE IS A CHANCE YOU ARE GETTING \n TO CHANGE YOUR LIFE."
]
STUDY_TIPS= [
    "Study for 25 minutes, then take a 5-minute break.",
    "Write notes in your own words",
    "Practice one small problem every day."
]
notes = []
response = [
    "sorry main isse samajh nhi paayi can you type again.",
    "shayad ye feature abhi add nhi hua hai, TYPE 'help' to see all option.",
    "sorry but not able to understand your command."
]
from memory.memory import check_database_tables
initialize_memory()
initialize_conversation_history()
check_database_tables()
save_conversation

# SECTION 2: LOCAL AI, CONVERSATION HISTORY, VOICE, AND MEMORY
# ============================================================
# SENORITA - TTS + FUNCTION BLOCK
# ============================================================


from datetime import datetime, timedelta
from urllib.parse import quote


# ============================================================
# TTS CONFIGURATION
# ============================================================


def ask_local_ai(question):
    try:
        # System instructions
        messages = [
            {
                "role": "system",
                "content": (
                    "You are Senorita, a friendly personal AI assistant. "
                    "Reply naturally and clearly. "
                    "Remember the context of the ongoing conversation. "
                    "Understand follow-up questions using previous messages. "
                    "Prefer short answers."
                )
            }
        ]

        # Retrieve previous conversation
        print("Current conversation ID:", current_conversation_id)
        history = get_conversation_history(current_conversation_id)
        print("Conversation history:", history)

        # Add previous messages to AI context
        for role, content, created_at in history:
            if role in ("user", "assistant"):
                messages.append({
                    "role": role,
                    "content": content
                })

        # Add current question
        messages.append({
            "role": "user",
            "content": question
        })

        # Send conversation to Ollama
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen2.5:3b",
                "messages": messages,
                "stream": False
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()
        answer = data.get("message", {}).get("content", "")

        # Check empty response
        if not answer or not answer.strip():
            return "Sorry, I could not generate an answer."

        print("Senorita:", answer)

        # Save conversation
        try:
            save_conversation(
                current_conversation_id,
                "user",
                question
            )

            save_conversation(
                current_conversation_id,
                "assistant",
                answer
            )

        except Exception as db_error:
            print("Conversation saving error:", db_error)

        # Return answer to GUI
        return answer

    except requests.exceptions.RequestException as error:
        print("Senorita: Local AI is unavailable.")
        print("Connection error:", error)

        return "Sorry, my local AI is not available right now."

    except Exception as error:
        print("Senorita: An unexpected error occurred.")
        print("Error type:", type(error).__name__)
        print("Error details:", error)

        return "Sorry, something went wrong."


def get_conversation_history(conversation_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content, created_at
        FROM conversation_history
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    messages = cursor.fetchall()
    conn.close()
    return messages


def delete_conversation(conversation_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM conversation_history
        WHERE conversation_id = ?
    """, (conversation_id,))

    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    return deleted_count


def delete_all_conversations():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM conversation_history")

    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    return deleted_count

def show_current_conversation():
    print("Current Chat ID:", current_conversation_id)

    messages = get_conversation_history(current_conversation_id)

    print("Messages found:", len(messages))

    if not messages:
        print("Is chat mein koi saved messages nahi hain.")
        return

    for role, content, created_at in messages:
        print(f"{role}: {content}")


INDIAN_VOICE = "en-IN-NeerjaNeural"

# Offline fallback
offline_engine = pyttsx3.init()
VOICE_INDEX = 1

voices = offline_engine.getProperty("voices")
offline_engine.setProperty("voice", voices[VOICE_INDEX].id)
offline_engine.setProperty("rate", 165)
offline_engine.setProperty("volume", 1.0)

def set_voice(index):
    global VOICE_INDEX

    voices = offline_engine.getProperty("voices")

    if 0 <= index < len(voices):
        VOICE_INDEX = index
        offline_engine.setProperty("voice", voices[index].id)


def setup_offline_voice():
    """
    Select an Indian voice if one is installed.
    Otherwise select an English voice.
    """
    voices = offline_engine.getProperty("voices")

    # 1. Try Indian voice
    for voice in voices:
        name = voice.name.lower()
        voice_id = voice.id.lower()

        if (
            "india" in name
            or "heera" in name
            or "en-in" in name
        ):
            offline_engine.setProperty("voice", voice.id)
            return

    # 2. Try English voice
    for voice in voices:
        name = voice.name.lower()
        voice_id = voice.id.lower()

        if "english" in name or "en-" in voice_id:
            offline_engine.setProperty("voice", voice.id)
            return


setup_offline_voice()


async def indian_tts(text, output_file):
    """
    Generate Indian English speech using Edge TTS.
    """
    communicate = edge_tts.Communicate(
        text,
        INDIAN_VOICE,
        rate="+0%",
        volume="+0%"
    )

    await communicate.save(output_file)

GUI_MODE = False
VOICE_ENABLED = True

def speak(text, force=False):

    if GUI_MODE and (not force or not VOICE_ENABLED):
        return

    temp_file = None

    # Your existing TTS code continues here
    

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as file:
            temp_file = file.name

        asyncio.run(
            indian_tts(text, temp_file)
        )

        playsound(temp_file)

    except Exception as e:
        print(f"Online Indian TTS unavailable: {e}")
        print("Using offline pyttsx3...")

        try:
            offline_engine.say(text)
            offline_engine.runAndWait()

        except Exception as offline_error:
            print(f"Offline Voice Error: {offline_error}")

    finally:
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass


import sqlite3

DB_NAME = "senorita.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_memory():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE NOT NULL,
            value TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

def initialize_conversation_history():
    conn = connect_db
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXIXTS conversation_history(
            id INTEGER PRIMARY KEY AUTOINCREMNET,
            conversation_id TEXT NOT NULL,
            roll TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
            )
    """)

    conn.commit()
    conn.close()
    


def remember(key, value):
    conn = connect_db()
    cursor = conn.cursor()

    now = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO memories (key, value, created_at, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(key)
        DO UPDATE SET
            value = excluded.value,
            updated_at = excluded.updated_at
    """, (key, value, now, now))

    conn.commit()
    conn.close()


def recall(key):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT value FROM memories WHERE key = ?",
        (key,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return None


def forget(key):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM memories WHERE key = ?",
        (key,)
    )

    conn.commit()
    conn.close()




# SECTION 3: ASSISTANT COMMAND FUNCTIONS
# ============================================================
# FUNCTIONS - ALPHABETICAL ORDER
# ============================================================

def asking(task=""):

    reply = task.lower().strip()

    if reply in ["i am fine", "good", "fine", "i am good"]:
        print("It's good to hear.")
        speak("It's good to hear.")
        return "It's good to hear."

    print("I am fine. Tell me how you are.")
    speak("I am fine. Tell me how you are.")

    return "I am fine. Tell me how you are."


def abuse(task=""):

    reply = task.lower().strip()

    if reply in ["sorry", "soory", "maaf kardo", "maaf kar do"]:
        print("Senorita: It's okay.")
        speak("It's okay.")
        return "It's okay."

    print("Senorita: Say sorry.")
    speak("Say sorry.")

    return "Say sorry."


def busy():
    print("NOTHING JUST HELPING YOU.")
    speak("Nothing, just helping you.")


def CLEAR_NOTES(*args):

    if os.path.exists(NOTES_FILE):

        with open(
            NOTES_FILE,
            "w",
            encoding="utf-8"
        ) as file:
            file.write("")

        print(
            "Senorita:\n"
            "Your notes have been cleared."
        )

        speak(
            "Your notes have been cleared."
        )

    else:

        print(
            f"Senorita:\n"
            f"No notes file exists, {users}."
        )

        speak(
            f"No notes file exists, {users}."
        )


def coins():

    result = random.choice(
        ["HEADS", "TAILS"]
    )

    print(result)
    speak(result)


def day_month_year(intent):

    if intent == "day":

        today = datetime.now().strftime("%A")

        print(today)
        speak(today)

    elif intent == "month":

        month_name = datetime.now().strftime("%B")

        print(month_name)
        speak(month_name)

    elif intent == "year":

        year_name = datetime.now().strftime("%Y")

        print(year_name)
        speak(year_name)


def dies():

    result = random.randint(1, 6)

    print(result)
    speak(result)

def fallback(TASK):
    answer = ask_local_ai(TASK)
    print("Senorita:", answer)


def games():

    speak(
        "Would you like to play the "
        "guess game or rock paper scissors?"
    )

    game_choice = get_user_input(
        "1. GUESS GAME\n"
        "2. ROCK PAPER SCISSORS (RPS)\n"
    ).lower().strip()

    # --------------------------------------------------------
    # Guess Game
    # --------------------------------------------------------

    if game_choice in [
        "guess game",
        "guess",
        "1"
    ]:

        print(
            "RULES: I will choose a number "
            "and you have to guess it."
        )

        speak(
            "I will choose a number "
            "and you have to guess it."
        )

        try:
            maximum = int(
                get_user_input("ENTER MAXIMUM NUMBER: ")
            )

        except ValueError:
            speak("Please enter a valid number.")
            return

        if maximum < 1:
            speak(
                "Maximum number must be greater than zero."
            )
            return

        number_to_guess = random.randint(
            0,
            maximum
        )

        while True:

            try:
                guess = int(
                    get_user_input("CHOOSE A NUMBER: ")
                )

            except ValueError:
                speak("Please enter a valid number.")
                continue

            if number_to_guess == guess:

                print("YOU WON!")
                speak("You won!")
                break

            elif guess > number_to_guess:

                print("IT'S HIGH.")
                speak("It's high.")

            else:

                print("IT'S LOW.")
                speak("It's low.")

    # --------------------------------------------------------
    # Rock Paper Scissors
    # --------------------------------------------------------

    elif game_choice in ["rps", "2"]:

        computer_choice = random.choice(
            ["rock", "paper", "scissors"]
        )

        speak(
            "Enter rock, paper or scissors."
        )

        user_choice = get_user_input(
            "YOUR CHOICE: "
        ).lower().strip()

        if user_choice not in [
            "rock",
            "paper",
            "scissors"
        ]:

            speak(
                "Please choose rock, paper or scissors."
            )
            return

        print(
            f"Senorita chose {computer_choice}"
        )

        speak(
            f"Senorita chose {computer_choice}"
        )

        if user_choice == computer_choice:

            print("TIE")
            speak("Tie.")

        elif (
            (user_choice == "rock"
             and computer_choice == "scissors")
            or
            (user_choice == "paper"
             and computer_choice == "rock")
            or
            (user_choice == "scissors"
             and computer_choice == "paper")
        ):

            print("YOU WON")
            speak("You won.")

        else:

            print("SENORITA WON")
            speak("Senorita won.")

    else:

        speak(
            "Please choose guess game "
            "or rock paper scissors."
        )


def goodbye():

    print(
        f"BYE {users}. See you after some time."
    )

    speak(
        f"Bye {users}. See you after some time."
    )


def greeting(users="there"):
    print(f"HELLO {users}")

    speak(f"Hello {users}")


def greeting2():

    print(
        f"YOU ARE WELCOME {users}"
    )

    speak(
        f"You are welcome {users}"
    )


def help_command():

    print(
        "THERE ARE MULTIPLE COMMANDS "
        "AVAILABLE FOR YOUR HELP."
    )

    speak(
        "There are multiple commands "
        "available for your help."
    )

    for category in categories:

        print(f"\n{category}")

        for intent in categories[category]:

            print(f"  {intent}")

def just():
    print("yes")
    speak("yes")

def love():

    print("It's good to hear.")
    speak("It's good to hear.")


def make_note(task="", *args):

    clean_text = task.lower()

    # Don't create a note for delete/show commands
    invalid_words = [
        "delete",
        "clear",
        "show",
        "remove"
    ]

    for word in invalid_words:

        if word in clean_text:
            return

    keywords = [
        "make a note",
        "write a note",
        "make note",
        "write note",
        "note down",
        "add note"
    ]

    for word in keywords:
        clean_text = clean_text.replace(
            word,
            ""
        )

    note_content = clean_text.strip()

    if note_content:

        time_str = datetime.now().strftime(
            "%I:%M %p, %d %b"
        )

        with open(
            NOTES_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                f"[{time_str}] - "
                f"{note_content}\n"
            )

        print(
            f"Senorita: Note saved -> "
            f"'{note_content}'"
        )

        speak(
            "Your note has been saved."
        )

    else:

        print(
            "Senorita: "
            "You didn't tell me what to note."
        )

        speak(
            "You didn't tell me what to note."
        )


def manners():

    hour = datetime.now().hour

    if hour < 12:

        message = (
            f"Good morning {users}"
        )

    elif hour < 17:

        message = (
            f"Good afternoon {users}"
        )

    elif hour < 21:

        message = (
            f"Good evening {users}"
        )

    else:

        message = (
            f"Good night {users}"
        )

    print(message)
    speak(message)


def marry():

    print(
        "I am an AI assistant, "
        "so I can't marry."
    )

    speak(
        "I am an AI assistant, "
        "so I can't marry."
    )


def mental():

    print(
        "Yes, I am mental, same as you."
    )

    speak(
        "Yes, I am mental, same as you."
    )


def motivation():

    line = random.choice(lines)

    print(line)
    speak(line)


def name():
    

    print(users)
    speak(users)


def name1():

    message = (
        "Myself Senorita, "
        "your own assistant."
    )

    print(message)
    speak(message)


def name2():

    global users

    while True:

        speak("Enter your name.")

        new_name = get_user_input(
            "ENTER YOUR NAME: "
        ).strip()

        if new_name.lower() in [
            "boss",
            "sir"
        ]:

            print(
                "This name is reserved. "
                "Please enter another name."
            )

            speak(
                "This name is reserved. "
                "Please enter another name."
            )

        elif not new_name:

            print(
                "Name cannot be empty."
            )

            speak(
                "Name cannot be empty."
            )

        else:

            users = new_name

            print(
                f"HELLO {users}"
            )

            speak(
                f"Hello {users}"
            )

            break




def open_apps(task=""):

    app_name = task.lower().strip()

    remove_words = [
        "open application",
        "open app",
        "launch application",
        "launch app",
        "start application",
        "start app"
    ]

    for word in remove_words:
        app_name = app_name.replace(word, "")

    app_name = app_name.strip()

    if not app_name:

        speak(
            "Please enter app name."
        )

        return

    try:

        result = subprocess.run(
            [
                "powershell",
                "-Command",
                "Get-StartApps | "
                "Select-Object Name, AppID | "
                "ConvertTo-Json"
            ],
            capture_output=True,
            text=True,
            check=True
        )

        import json

        apps = json.loads(
            result.stdout
        )

        if isinstance(apps, dict):
            apps = [apps]

        search_name = app_name.lower()

        matches = [
            app
            for app in apps
            if search_name in app["Name"].lower()
        ]

        if not matches:

            print(
                f"{app_name} could not be found."
            )

            speak(
                f"{app_name} could not be found."
            )

            return

        exact_match = next(
            (
                app
                for app in matches
                if app["Name"].lower()
                == search_name
            ),
            None
        )

        selected_app = (
            exact_match
            if exact_match
            else matches[0]
        )

        print(
            f"Opening {selected_app['Name']}..."
        )

        speak(
            f"Opening {selected_app['Name']}."
        )

        subprocess.run(
            [
                "explorer.exe",
                f"shell:AppsFolder\\"
                f"{selected_app['AppID']}"
            ]
        )

    except Exception as error:

        print(
            f"{app_name} could not be opened."
        )

        speak(
            f"{app_name} could not be opened."
        )

        print(f"Error: {error}")


def open_browser(task=""):

    website = ""

    if task:

        website = task.lower()

        words_to_remove = [
            "open",
            "browser",
            "run",
            "kholo",
            "karo",
            "browse"
        ]

        for word in words_to_remove:

            website = website.replace(
                word,
                ""
            )

        website = website.strip()

    if not website:

        speak(
            "Enter website name."
        )

        website = get_user_input(
            "ENTER WEBSITE NAME: "
        ).strip().lower()

    if not website:

        speak(
            "Please enter website name."
        )

        return

    if not website.startswith(
        ("http://", "https://")
    ):

        if "." not in website:
            website += ".com"

        website = (
            "https://" + website
        )

    print(
        f"Opening {website}..."
    )

    speak(
        f"Opening {website}"
    )

    webbrowser.open(website)


def open_chrome():

    print(
        "Opening Google Chrome..."
    )

    speak(
        "Opening Google Chrome."
    )

    try:

        os.startfile("chrome")

    except FileNotFoundError:

        print(
            "Google Chrome was not found."
        )

        speak(
            "Google Chrome was not found."
        )


def open_edge():

    print(
        "Opening Microsoft Edge..."
    )

    speak(
        "Opening Microsoft Edge."
    )

    paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    ]

    for path in paths:

        if os.path.exists(path):

            os.startfile(path)
            return

    print(
        "Microsoft Edge was not found."
    )

    speak(
        "Microsoft Edge was not found."
    )


def open_notepad():

    print(
        "Opening Notepad..."
    )

    speak(
        "Opening Notepad."
    )

    try:

        os.startfile("notepad")

    except FileNotFoundError:

        print(
            "Notepad was not found."
        )

        speak(
            "Notepad was not found."
        )


def open_youtube():

    print(
        "Opening YouTube..."
    )

    speak(
        "Opening YouTube."
    )

    webbrowser.open(
        "https://www.youtube.com"
    )


def password():

    characters = (
        string.ascii_letters
        + string.digits
    )

    generated_password = "".join(
        random.choice(characters)
        for _ in range(8)
    )

    print(
        f"YOUR PASSWORD: "
        f"{generated_password}"
    )

    speak(
        f"Your password is "
        f"{generated_password}"
    )


def question():

    message = (
        "Hey, I am Senorita, "
        "your assistant."
    )

    print(message)
    speak(message)


def question01():

    message = (
        "I was created by my boss."
    )

    print(message)
    speak(message)


def remainder():

    current_time = datetime.now()

    elapsed_time = (
        current_time - start_time
    )

    if elapsed_time >= timedelta(
        minutes=5
    ):

        print(
            "WATER REMINDER"
        )

        speak(
            "Water reminder."
        )


def screen():
    speak("Screen cleared.")
    return "CLEAR_SCREEN"


def show_notes(*args):

    if not os.path.exists(
        NOTES_FILE
    ):

        print(
            "No notes file found."
        )

        speak(
            "No notes file found."
        )

        return

    with open(
        NOTES_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        saved_notes = file.readlines()

    if not saved_notes:

        print(
            "Your notes file is empty."
        )

        speak(
            "Your notes file is empty."
        )

        return

    print("\n--- YOUR NOTES ---")

    speak(
        "Here are your notes."
    )

    for index, note in enumerate(
        saved_notes,
        1
    ):

        clean_note = note.strip()

        print(
            f"{index}. {clean_note}"
        )

        speak(
            f"Note {index}: "
            f"{clean_note}"
        )

    print("------------------")



def songs(task=""):

    task_clean = task.lower().strip()

    remove_words = [
        "play song",
        "play a song",
        "search song",
        "search for song",
        "find song",
        "song",
        "play",
        "songs"
    ]

    for word in remove_words:
        task_clean = task_clean.replace(word, "")

    song_name = task_clean.strip()

    if not song_name:
        return "Please specify a song name."

    search_query = f"{song_name} lyrics"

    url = (
        "https://www.google.com/search?q="
        + quote(search_query)
    )

    print(f"Searching lyrics for '{song_name.title()}'...")

    speak("Opening lyrics search on Google.")

    webbrowser.open(url)

    return f"Searching lyrics for {song_name.title()}."



def status():

    elapsed = (
        datetime.now() - start_time
    )

    print("NAME : SENORITA")
    print(f"USER : {users}")
    print(f"UPTIME : {elapsed}")
    print("STATUS : ONLINE")

    speak(
        f"Name Senorita. "
        f"User {users}. "
        f"Status online."
    )


def stopwatch():

    speak(
        "Press enter to stop."
    )

    start = time.time()

    get_user_input(
        "PRESS ENTER TO STOP: "
    )

    end = time.time()

    elapsed = end - start

    print(
        f"{elapsed:.2f} seconds"
    )

    speak(
        f"{elapsed:.2f} seconds"
    )


def study_tips():

    study = random.choice(
        STUDY_TIPS
    )

    print(study)
    speak(study)


def system_status(*args):

    cpu_usage = psutil.cpu_percent(
        interval=1
    )

    ram = psutil.virtual_memory()

    ram_percent = ram.percent

    battery = (
        psutil.sensors_battery()
    )

    print(
        "\n----- SENORITA SYSTEM MONITOR -----"
    )

    print(
        f"CPU Usage: {cpu_usage}%"
    )

    print(
        f"RAM Usage: {ram_percent}% "
        f"({round(ram.used / (1024**3), 2)} GB / "
        f"{round(ram.total / (1024**3), 2)} GB)"
    )

    speak(
        f"CPU usage is {cpu_usage} percent. "
        f"RAM usage is {ram_percent} percent."
    )

    if battery:

        if battery.power_plugged:
            power_status = "plugged in"
        else:
            power_status = "discharging"

        print(
            f"Battery: {battery.percent}% "
            f"({power_status})"
        )

        speak(
            f"Battery is {battery.percent} percent "
            f"and currently {power_status}."
        )

    else:

        print(
            "Battery: Desktop system"
        )

        speak(
            "This is a desktop system "
            "with no battery."
        )

    print(
        "-----------------------------------\n"
    )


def tell_date():

    current_date = datetime.now().strftime(
        "%d-%m-%Y"
    )

    print(current_date)
    speak(current_date)


def tell_time():

    current_time = datetime.now().strftime(
        "%I:%M %p"
    )

    print(current_time)
    speak(current_time)


def timer(task=""):

    try:
        seconds = int(task.split()[-1])

    except (ValueError, IndexError):
        return "Please specify the timer duration in seconds."

    if seconds <= 0:
        return "Please enter a positive number."

    speak(f"Timer started for {seconds} seconds.")

    while seconds > 0:
        print(seconds)
        time.sleep(1)
        seconds -= 1

    print("TIME'S UP")
    speak("Time's up.")

    return "Timer completed."


def google_search(task=""):

    query = ""

    if task:

        query = task

        remove_words = [
            "search",
            "isse search karo",
            "karo"
        ]

        for word in remove_words:

            query = query.replace(
                word,
                ""
            )

        query = query.strip()

    if not query:

        speak(
            "What do you want to search?"
        )

        query = get_user_input(
            "WHAT DO YOU WANT TO SEARCH: "
        ).strip()

    if not query:
        return

    print(
        f"Searching for: {query}"
    )

    url = (
        "https://www.google.com/search?q="
        + quote(query)
    )

    webbrowser.open(url)


def tell_day():

    today = datetime.now().strftime(
        "%A"
    )

    print(today)
    speak(today)


# ============================================================
# END OF FUNCTION BLOCK
# ============================================================



# SECTION 4: INTENT PHRASES
#--- matching word phrase----
INTENTS = {
    "delete_old_conversation": [
        "delete an old chat",
        "delete previous chat",
        "purani chat delete karo",
        "old chat delete kardo"
    ],
    "get_conversation_history":[
        "mujhe chat history do",
        "get me my chat history",
        "show me chat history",
        "show my chat"
    ],
    "delete_conversation":[
        "chat delete kardo",
        "delete chat",
        "caht delete"
    ],
    "delete_all_conversations":[
        "sari chat delete kardo",
        "delete all my chat",
        "nayi poorani jitni bhi hcat hai unhe delete kardo"
    ],
    "abuse": [
        "motherfucker",
        "fuck you",
        "bitch",
        "idiot",
        "stupid",
        "bhenchod",
        "madarchod",
        "dalli"
       ],

    "system_status": [
        "system status",
        "system performance",
        "cpu usage",
        "ram usage",
        "battery status",
        "pc status",
        "system health"
    ],
    "songs":[
        "play a song",
        "ek song play kar sakti ho",
        "play one hindi songs",
        "play a english song",
        "ek gana gaa do",
        "mere liye gana ga do",
        "please sing a song",
        "sing a song",
        "sing a hindi song",
        "sing a english song"
    ],
    "youtube": [
        "open youtube",
        "youtube kholo",
        "youtube open karo"
    ],
    "open_apps":[
        "apps open karo",
        "open app",
        "app kholo"

    ],

    "browser":[
        "open browser",
        "browser",
        "browser run kao"
        "browser kholo",
        "browse open karo"
        "open website",
        "website kholo",
        "website run karo"
    ],

    "chrome": [
        "open chrome",
        "chrome kholo",
        "chrome open karo"
    ],

    "edge": [
        "open microsoft edge",
        "open edge",
        "microsoft edge kholo",
        "edge kholo"
    ],
    "notepad":[
        "open notepad",
        "notepad kholo",
        "notepad open karo"
    ],
    
    "manners": [
        "good morning",
        "good afternoon",
        "good evening",
        "good night",
        "wish me good morning",
        "wish me good afternoon",
        "wish me good evening",
        "wish me good night",
        "morning",
        "afternoon",
        "evening"

    ],

    "time" : [
        "what time",
        "time",
        "current time",
        "tell me time"

    ],
    "date" :[
        "what date",
        "date",
        "current date",
        "tell me date"

    ],
    "goodbye" :[
        "bye",
        "goodbye",
        "see you",
        "see you later"
    ],
    "greeting" : [
        "hey",
        "hello",
        "hii",
        "hi",
        "whatsapp",
        "hey senorita"
        "hii senorita",
        "hello senorita",
        "namaste"
    ],
    "name1" :[
        "tell me your name",
        "what is your name",
        "your name",
        "what's your name"
    ],
    "asking" :[
        "how are you",
        "how are u",
        "you are fine",
        "tell me you are fine",
        "kaise ho aap",
        "kya haal hai",
        "kaise ho"
    ],
 
    "greeting2":[
        "thank you",
        "thanks"

    ],
    "motivation":[
        "motivate me",
        "i am very sad",
        "i am having a bad day",
        "i want a motivation",
        "tell me something motivational"
    ],
    "coins":[
        "toss a coin",
        "toss",
        "coins",
        "please toss a coin"
    ],
    "dies":[
        "throw a dies",
        "dies"

    ],
    "remainder":[
        "water remainder",
        "remainder",
        "set a remainder"
    ],

    "remember":[
        "remember",
        "remember that",
        "yaad rakhna",
        "isko yaad rakhna"

    ],

    "games":[
        "i want to play a gaem",
        "games",
        "please play games",
        "feeling bored",
        "boring",
        "lets play a game"
    ],
    "password":[
        "create a password",
        "password",
        "password set kardo",
        "set a password",
    ],
    "study_tips":[
        "study tips",
        "tell me some study tips",
        "tips for study",
        "padhayi ke liye kuch tips"

    ],
    "screen":[
        "clear screen",
        "can you clear our chat",
        "delete our chat",
        "hamari baate delete kardo"
        
    ],
    "make_note":[
        "make a note",
        "write a note",
        "make note",
        "write note",
        "note down",
        "add note"
    ],
    "show_note":[
        "show my notes",
        "show notes",
        "show note",
        "read notes",
        "open notes"
    ],
    "clear_note":[
       "clear my notes",
        "clear notes",
        "delete my notes",
        "delete notes",
        "delete all notes",
        "clear all notes",
        "delete note",    # Exact match for "delete note"
        "clear note"
    ],
    "busy":[
        "what are you doing",
        "you are doing something",
        "tum kya kar rahi ho",
        "tum kuch kar rahi ho",
        "kya tum busy ho"
    ],
    "stopwatch":[
        "set a stopwatch",
        "stopwatch",
        "ek stopwatch set kardo"        

    ],

    "search":[
        "isse search karo",
        "search karo",
        "search this",
        "show me search result"
    ],
    "timer":[
        "set a timer",
        "set timer",
        "timer",
        "ek timer laga do",
        "timer lagao",
        "ek timer set kardo"
    ],
    
    "day":{
        "day",
        "today's day",
        "current day",
        "today",
        "which day",
        "what day",
        "ye konsa din hai",
        "din batao",
        "aaj konsa din hai",
        "din konsa hai"
    },
    "month":[
        "month",
        "current month",
        "which month",
        "what month",
        "ye konsa month hai",
        "month batao",
        "ye konsa mahina hai",
        "mahina batao"
    ],
    "year":[
        "year",
        "current year",
        "which year",
        "what year",
        "ye konsa saal hai",
        "saal batao"
    ],
    "help":[
        "i want a help",
        "help",
        "can you help me",
        "i need your help",
        "mujhe madad chaiye",
        "meri madad karo",
        "meri madaa karogi"

    ],
    "name":[
        "what is my name",
        "do you know who i am",
        "tell me my name",
        "my name",
        "mera naam kya hai",
        "tum janti ho maine kon hun",
        "tum mujhe jaanti ho",
        "mere baare mein jaanti ho"
    ],
    "name2":[
        "change ny name",
        "please change my name",
        "change name",
        "mera naam badal do.",
        "mujhe apna naam badalna hai",
        "kya mera naam badaldogi",
        "can i chnage my name"
    ],
    "love":[
        "i love you",
        "i like you",
        "love you",
        "like you",
        "main tumse pyaar karta hun",
        "main tumhe pasand karta hun"
    ],
    "marry":[
        "mujhse shaadi karogi",
        "mujhse shaadi karlo",
        "kya mujhse shaadi karogi",
        "will you marry me",
        "marry me"
    ],
    "mental":[
        "kya tum pagal ho",
        "pagal kahi ki",
        "puri pagal ho tum",
        "pagal",
        "you are mental",
        "mental"
    ],
    "status":[
        "kya status hai",
        "status batao",
        "status",
        "what's the status ",
        "senorita your status",
        "waise kya status hai"
    ],
    "who_are_you":[
        "who are you",
        "tum kon ho",
        "hey tum kon ho",
        "who are u"

        ],
    "just":[
        "hmm",
        "yes",
        "okay",
        "i see"
    ],
    "who_created_you":[
        "who created you",
        "tumhe kisne banaya",
        "tum kaise bane",
        "who creates u"
    ]

}



# SECTION 5: MESSAGE ROUTING AND HELP CATEGORIES
def process_message(task):
    try:
        intent = find_intent(task)

        if intent is None:
            return ask_local_ai(task)

        output = io.StringIO()

        with redirect_stdout(output):
            if intent in ["day", "month", "year"]:
                day_month_year(intent)

            elif intent == "goodbye":
                goodbye()

            elif intent in [
                "search",
                "make_note",
                "timer",
                "songs",
                "open_apps",
                "abuse",
                "asking"
            ]:
                COMMAND_FUNCTIONS[intent](task)

            elif intent in COMMAND_FUNCTIONS:
                result = COMMAND_FUNCTIONS[intent]()

                if result == "CLEAR_SCREEN":
                    return result

            else:
                return ask_local_ai(task)

        result = output.getvalue().strip()

        return result if result else "Command executed successfully."

    except Exception as e:
        print(f"Error in process_message: {e}")
        return f"Sorry, this command encountered an error: {e}"


def find_intent(task):
    found_intent = None
    best_match_length = 0

    for intent_name, command_list in INTENTS.items():
        for cmd in command_list:
            if cmd in task and len(cmd) > best_match_length:
                found_intent = intent_name
                best_match_length = len(cmd)

    return found_intent

categories = {
    "general"  :["time","date" ," day" ,"month","year","status"],
    "ENTERTAINMENT" : ["JOKES","GAMES","COINS","DIES"],
    "NOTES" :["SAVE NOTES","SHOW NOTES","CLEAR NOTES"],
    "SYSTEM":["OPEN_APPS","SCREEN","CHROME","EDGE","NOTEPAD"]
}



# SECTION 6: MAIN LOOP AND CONVERSATION MANAGEMENT
#-----LOGIN SECTION-----
def main():
    global INPUT_MODE 
    INPUT_MODE = input(
    "\n CHOOSE INPUT: [K]EYBOARD OR [V]OICE"
    ).lower().strip()
    users = True

    while users:

        TASK = get_user_input().lower()

        if not TASK:
            continue
        

        found_intent = None
        best_match_length = 0

        
        for intent_name, command_list in INTENTS.items():
            for cmd in command_list:
                if cmd in TASK and len(cmd) > best_match_length:
                    found_intent = intent_name
                    best_match_length = len(cmd)

        print(" ")



        print("DEBUG found_intent:", found_intent)
        
        if found_intent:
            if found_intent in ["day", "month", "year"]:
                day_month_year(found_intent)

            elif found_intent == "goodbye":
                goodbye()
                users = False

            
            elif found_intent in ["search", "browser", "make_note", "sing_song"]:  
                COMMAND_FUNCTIONS[found_intent](TASK)

            elif found_intent in COMMAND_FUNCTIONS:  # Baaki bache normal functions ke liye
                COMMAND_FUNCTIONS[found_intent]()

            else:
                print(f"Senorita: '{found_intent}' functions map mein miss hai!")
        else:
            fallback(TASK)




start_time = datetime.now()

def delete_current_conversation():
    deleted_count = delete_conversation(current_conversation_id)

    if deleted_count > 0:
        print("Senorita: Current chat deleted successfully.")
        speak("Current chat deleted successfully.")
    else:
        print("Senorita: No messages found in current chat.")
        speak("No messages found in current chat.")


def show_all_conversations():
    conversations = get_all_conversations()

    if not conversations:
        print("Senorita: No previous chats found.")
        speak("No previous chats found.")
        return

    print("\n--- SAVED CONVERSATIONS ---")

    for index, (chat_id, last_date, total_messages) in enumerate(conversations, start=1):
        print(f"{index}. Chat ID: {chat_id}")
        print(f"   Last activity: {last_date}")
        print(f"   Messages: {total_messages}")

    print("---------------------------")


def delete_old_conversation():
    conversations = get_all_conversations()

    # Current chat ko list se exclude karo
    old_chats = [
        chat for chat in conversations
        if chat[0] != current_conversation_id
    ]

    if not old_chats:
        print("Senorita: No previous chats found.")
        speak("No previous chats found.")
        return

    print("\n--- PREVIOUS CHATS ---")

    for index, (chat_id, last_date, total_messages) in enumerate(old_chats, start=1):
        print(f"{index}. Chat ID: {chat_id}")
        print(f"   Last activity: {last_date}")
        print(f"   Messages: {total_messages}")

    try:
        choice = int(input("\nEnter chat number to delete: "))

        if choice < 1 or choice > len(old_chats):
            print("Invalid chat number.")
            return

        selected_chat_id = old_chats[choice - 1][0]

        confirm = input("Are you sure you want to delete this chat? (yes/no): ")

        if confirm.lower() == "yes":
            deleted = delete_conversation(selected_chat_id)
            print(f"Senorita: {deleted} messages deleted.")
        else:
            print("Deletion cancelled.")

    except ValueError:
        print("Please enter a valid number.")



def get_user_input(prompt="\nYOU"):
    if INPUT_MODE == "v":
        return listen().strip()

    elif INPUT_MODE == "k":
        return input(prompt).strip()


#command section ------


# SECTION 7: USER INPUT AND COMMAND DISPATCH MAP

COMMAND_FUNCTIONS = {
    "greeting": lambda: greeting("there"),
    "time": tell_time,
    "goodbye": goodbye,
    "manners": manners,
    "date": tell_date,
    "name": name,
    "name1": name1,
    "asking": asking,
    "abuse" : abuse,
    "greeting2": greeting2,
    "motivation": motivation,
    "coins": coins,
    "dies": dies,
    "password": password,
    "remainder": remainder,
    "study_tips": study_tips,
    "screen": screen,
    "system_status":system_status,
    "name2": name2,
    "timer": timer,
    "stopwatch": stopwatch,
    "games": games,
    "make_note": make_note,
    "show_note":show_notes,
    "clear_note": CLEAR_NOTES,
    "busy": busy,
    "help": help_command,
    "love":love,
    "marry":marry,
    "mental":mental,
    "youtube":open_youtube,
    "chrome":open_chrome,
    "edge":open_edge,
    "notepad": open_notepad,
    "browser": open_browser,
    "open_apps":open_apps,
    "search":google_search,
    "status":status,
    "just":just,
    "who_created_you": question01,
    "who_are_you": question,
    "songs" : songs,
    "get_conversation_history": show_current_conversation,
    "delete_all_conversations": delete_all_conversations,
    "delete_conversation": delete_current_conversation,
    "delete_old_conversation": delete_old_conversation,
 }








# SECTION 8: SCRIPT ENTRY POINT
if __name__ == "__main__":
    main()
