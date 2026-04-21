from flask import Flask, render_template, request, redirect, url_for
import json, os

app = Flask(__name__)

DATA_FILE = "story.json"

class Node:
    def __init__(self, text):
        self.text = text
        self.next = None
        self.prev = None

class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def add_node(self, text):
        new_node = Node(text)
        if not self.head:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            new_node.prev = self.tail
            self.tail = new_node

    def delete_node(self, index):
        current = self.head
        i = 0
        while current:
            if i == index:
                if current.prev:
                    current.prev.next = current.next
                else:
                    self.head = current.next
                if current.next:
                    current.next.prev = current.prev
                else:
                    self.tail = current.prev
                return
            current = current.next
            i += 1

    def to_list(self):
        result = []
        current = self.head
        while current:
            result.append(current.text)
            current = current.next
        return result

    def load_from_list(self, data):
        self.head = self.tail = None
        for item in data:
            self.add_node(item)

story = DoublyLinkedList()
current_index = 0

def save():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(story.to_list(), f, ensure_ascii=False, indent=2)

def load():
    global story
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            story.load_from_list(data)
    else:
        story.add_node("Despiertas en un bosque oscuro...")
        story.add_node("Escuchas un ruido extraño detrás de ti...")
        story.add_node("Encuentras una cabaña abandonada...")
        save()

load()

@app.route("/")
def index():
    scenes = story.to_list()
    current = scenes[current_index] if scenes else "No hay escenas"
    return render_template("index.html", scenes=scenes, current=current, index=current_index)

@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("text")
    if text:
        story.add_node(text)
        save()
    return redirect(url_for("index"))

@app.route("/next")
def next_scene():
    global current_index
    if current_index < len(story.to_list()) - 1:
        current_index += 1
    return redirect(url_for("index"))

@app.route("/prev")
def prev_scene():
    global current_index
    if current_index > 0:
        current_index -= 1
    return redirect(url_for("index"))

@app.route("/delete")
def delete():
    global current_index
    story.delete_node(current_index)
    if current_index > 0:
        current_index -= 1
    save()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
