import os
import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.fernet import Fernet, InvalidToken

selected_file = ""


def choose_file():
    global selected_file
    path = filedialog.askopenfilename(title="Select a file")
    if path:
        selected_file = path
        file_label.config(text=path)
        status.config(text="File selected.", fg="blue")


def generate_key():
    key = Fernet.generate_key()
    key_entry.delete(0, tk.END)
    key_entry.insert(0, key.decode())
    with open("secret.key", "wb") as f:
        f.write(key)
    status.config(text="New key generated and saved as secret.key", fg="green")


def load_key():
    path = filedialog.askopenfilename(
        title="Select key file", filetypes=[("Key files", "*.key"), ("All files", "*.*")]
    )
    if path:
        with open(path, "rb") as f:
            key = f.read().decode().strip()
        key_entry.delete(0, tk.END)
        key_entry.insert(0, key)
        status.config(text="Key loaded from file.", fg="blue")


def get_fernet():
    key = key_entry.get().strip()
    if not key:
        messagebox.showerror("Error", "Please generate or enter a key first.")
        return None
    try:
        return Fernet(key.encode())
    except Exception:
        messagebox.showerror("Error", "Invalid key format. Generate a new key or paste the correct one.")
        return None


def encrypt_file():
    if not selected_file:
        messagebox.showerror("Error", "Please select a file first.")
        return
    fernet = get_fernet()
    if fernet is None:
        return
    try:
        with open(selected_file, "rb") as f:
            data = f.read()
        encrypted = fernet.encrypt(data)
        base = os.path.splitext(selected_file)[0]
        out_path = base + "_encrypted.txt"
        with open(out_path, "wb") as f:
            f.write(encrypted)
        status.config(text="SUCCESS: Encrypted file saved as " + out_path, fg="green")
        messagebox.showinfo("Success", "File encrypted!\nSaved as:\n" + out_path)
    except Exception as e:
        status.config(text="Encryption failed.", fg="red")
        messagebox.showerror("Error", str(e))


def decrypt_file():
    if not selected_file:
        messagebox.showerror("Error", "Please select an encrypted file first.")
        return
    fernet = get_fernet()
    if fernet is None:
        return
    try:
        with open(selected_file, "rb") as f:
            data = f.read()
        decrypted = fernet.decrypt(data)
        folder = os.path.dirname(selected_file)
        name = os.path.basename(selected_file)
        if name.endswith("_encrypted.txt"):
            name = name[:-14] + ".txt"
        elif name.endswith(".enc"):
            name = name[:-4]
        out_path = os.path.join(folder, "decrypted_" + name)
        with open(out_path, "wb") as f:
            f.write(decrypted)
        status.config(text="SUCCESS: Decrypted file saved as " + out_path, fg="green")
        messagebox.showinfo("Success", "File decrypted!\nSaved as:\n" + out_path)
    except InvalidToken:
        status.config(text="ERROR: Wrong key or file is not encrypted.", fg="red")
        messagebox.showerror("Error", "Wrong key, or this file was not encrypted with this key.")
    except Exception as e:
        status.config(text="Decryption failed.", fg="red")
        messagebox.showerror("Error", str(e))


# ---------- Window ----------
root = tk.Tk()
root.title("File Encryption and Decryption")
root.geometry("620x420")
root.resizable(False, False)

tk.Label(root, text="File Encryption & Decryption", font=("Arial", 18, "bold")).pack(pady=10)
tk.Label(root, text="Securing Files Using Secret Key Encryption", font=("Arial", 10)).pack()

tk.Button(root, text="1. Select File", width=20, command=choose_file).pack(pady=10)
file_label = tk.Label(root, text="No file selected", fg="gray", wraplength=580)
file_label.pack()

tk.Label(root, text="2. Secret Key:", font=("Arial", 10, "bold")).pack(pady=(15, 2))
key_entry = tk.Entry(root, width=60)
key_entry.pack()

key_frame = tk.Frame(root)
key_frame.pack(pady=8)
tk.Button(key_frame, text="Generate Key", width=15, command=generate_key).grid(row=0, column=0, padx=5)
tk.Button(key_frame, text="Load Key File", width=15, command=load_key).grid(row=0, column=1, padx=5)

action_frame = tk.Frame(root)
action_frame.pack(pady=15)
tk.Button(action_frame, text="3. Encrypt", width=15, bg="#4CAF50", fg="white", command=encrypt_file).grid(row=0, column=0, padx=10)
tk.Button(action_frame, text="4. Decrypt", width=15, bg="#2196F3", fg="white", command=decrypt_file).grid(row=0, column=1, padx=10)

status = tk.Label(root, text="Ready.", wraplength=580)
status.pack(pady=10)

root.mainloop()