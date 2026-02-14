import tkinter as tk
from tkinter import scrolledtext
import requests

API_URL = "http://127.0.0.1:8000/chat"  # FastAPI backend

def send_message(event=None):
    user_input = entry.get()
    if user_input.strip() != "":
        chatbox.config(state=tk.NORMAL)
        chatbox.insert(tk.END, "You: " + user_input + "\n")
        entry.delete(0, tk.END)

        try:
            response = requests.post(API_URL, json={"message": user_input})
            if response.status_code == 200:
                bot_reply = response.json().get("reply", "Bot could not reply.")
            else:
                bot_reply = "Error: Unable to connect to server."
        except Exception as e:
            bot_reply = f"Error: {e}"

        chatbox.insert(tk.END, "Bot: " + bot_reply + "\n")
        chatbox.config(state=tk.DISABLED)
        chatbox.yview(tk.END)

root = tk.Tk()
root.title(" Health Chatbot")


chatbox = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=50, height=15, state=tk.DISABLED)
chatbox.pack(padx=10, pady=10)


entry = tk.Entry(root, width=40)
entry.pack(side=tk.LEFT, padx=(10, 0), pady=(0, 10))
entry.bind("<Return>", send_message)  

send_button = tk.Button(root, text="Send", command=send_message)
send_button.pack(side=tk.LEFT, padx=10, pady=(0, 10))

root.mainloop()
