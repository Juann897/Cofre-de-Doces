import os
from tkinter import *
from tkinter import messagebox
from pymongo import MongoClient
from cryptography.fernet import Fernet
from datetime import datetime

urimongo = "mongodb+srv://juan:Juan897@projetocofre.v4khsqr.mongodb.net/?appName=ProjetoCofre"
nomebanco = "halloween"
nomecolecao = "cofre_doces"
arquivochave = "secret.txt"

def chave():
    if os.path.exists(arquivochave):
        with open(arquivochave, "rb") as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(arquivochave, "wb") as f:
            f.write(key)
        return key

key = chave()
fernet = Fernet(key)

client = MongoClient(urimongo)
db = client[nomebanco]
cofre = db[nomecolecao]

def adddoce():
    nome = crianca.get().strip()
    tipo = doce.get().strip()
    quantidade = qtd.get().strip()

    if not nome or not tipo or not quantidade:
        messagebox.showwarning("Aviso", "Preencha todos os campos!")
        return

    try:
        quantidade = int(quantidade)
    except:
        messagebox.showerror("Erro", "Quantidade deve ser um número!")
        return

    doc = {
        "child": nome,
        "candy_type": fernet.encrypt(tipo.encode()),
        "qty": quantidade,
        "timestamp": datetime.now().isoformat()
    }
    cofre.insert_one(doc)
    messagebox.showinfo("Sucesso", f"Doce de {nome} adicionado!")
    crianca.delete(0, END)
    doce.delete(0, END)
    qtd.delete(0, END)

def listardoces():
    docs = cofre.find()
    text_box.delete(1.0, END)
    for d in docs:
        try:
            tipo = fernet.decrypt(d["candy_type"]).decode()
        except Exception:
            tipo = "<erro ao descriptografar>"
        text_box.insert(END, f"Criança: {d['child']}\n")
        text_box.insert(END, f"Doce: {tipo}\n")
        text_box.insert(END, f"Qtd: {d['qty']} | Hora: {d['timestamp']}\n")
        text_box.insert(END, "-----------------------------\n")

def limparcofre():
    if messagebox.askyesno("Confirmação", "Apagar todos os registros?"):
        cofre.delete_many({})
        text_box.delete(1.0, END)
        messagebox.showinfo("Cofre", "Cofre apagado!")

root = Tk()
root.title("Cofre de Doces Criptografado")
root.geometry("450x480")
root.configure(bg="#1e1e1e")

Label(root, text="Cofre de Doces", bg="#1e1e1e", fg="#ff9900", font=("Arial", 16, "bold")).pack(pady=10)

Label(root, text="Nome da Criança:", bg="#1e1e1e", fg="white").pack(anchor=W, padx=30)
crianca = Entry(root, width=40)
crianca.pack(padx=30, pady=3)

Label(root, text="Tipo de Doce:", bg="#1e1e1e", fg="white").pack(anchor=W, padx=30)
doce = Entry(root, width=40)
doce.pack(padx=30, pady=3)

Label(root, text="Quantidade:", bg="#1e1e1e", fg="white").pack(anchor=W, padx=30)
qtd = Entry(root, width=40)
qtd.pack(padx=30, pady=3)

Button(root, text="Adicionar", command=adddoce, bg="#ff9900", fg="black", width=12).pack(pady=5)
Button(root, text="Listar", command=listardoces, bg="#ff9900", fg="black", width=12).pack(pady=5)
Button(root, text="Limpar", command=limparcofre, bg="#d11a2a", fg="white", width=12).pack(pady=5)

text_box = Text(root, height=12, width=50, wrap=WORD, bg="#2e2e2e", fg="white")
text_box.pack(padx=10, pady=10)

root.mainloop()
