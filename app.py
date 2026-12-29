import base64
import html
from pathlib import Path

import streamlit as st

GITHUB_URL = ""

TEXT = {
    "en": {
        "placeholder": "Write down a task here...",
        "restore": "Restore", "clear": "Clear", "trash": "Trashbin", "export": "Export", "about": "About",
        "clear_msg": "Careful! This action will remove all tasks currently present on your list "
                     "and will send them in the trash bin.\n\nDo you want to proceed?",
        "empty_msg": "All tasks present in the trashbin are going to be erased.\n\nProceed?",
        "empty_btn": "Empty trash", "trash_empty": "The trash bin is empty.",
        "yes": "Proceed", "no": "Cancel", "file": "clearness_tasks.txt",
        "about_msg": "This website is a project that was created with the goal of having a better "
                     "understanding of code and user interface.\n\nIf you want to report a bug or "
                     "ask a question, do it on the GitHub page of the project.",
    },
    "fr": {
        "placeholder": "Écrivez une tâche ici...",
        "restore": "Restaurer", "clear": "Nettoyer", "trash": "Corbeille", "export": "Exporter", "about": "À propos",
        "clear_msg": "Attention, cette action supprimera toutes vos tâches actuelles, qui seront "
                     "placées dans la corbeille.\n\nVoulez-vous procéder ?",
        "empty_msg": "Toutes les tâches présentes dans la corbeille seront supprimées.\n\n"
                     "Voulez-vous procéder ?",
        "empty_btn": "Vider la corbeille", "trash_empty": "La corbeille est vide.",
        "yes": "Procéder", "no": "Annuler", "file": "clearness_taches.txt",
        "about_msg": "Ce site web est un projet qui a été produit dans le but d'en apprendre plus "
                     "sur le code et les interfaces utilisateurs.\n\nSi vous souhaitez signaler un "
                     "bug ou poser une question, faites-le sur la page GitHub du projet.",
    },
}

LOGO = Path(__file__).parent / "logo.png"

st.set_page_config(page_title="Clearness", page_icon="✅", layout="wide")

state = st.session_state
state.setdefault("tasks", [])
state.setdefault("trash", [])
state.setdefault("next_id", 0)
state.setdefault("menu_open", True)
state.setdefault("confirm_empty", False)


def detect_language():
    timezone = st.context.timezone or ""
    locale = st.context.locale or ""
    return "fr" if timezone == "Europe/Paris" or locale.upper().endswith("-FR") else "en"


if "lang" not in state:
    state.lang = detect_language()
t = TEXT[state.lang]


def set_language(code):
    state.lang = code


def add_task():
    text = state.new_task.strip()
    if text:
        state.tasks.append({"id": state.next_id, "text": text, "done": False})
        state.next_id += 1
    state.new_task = ""


def toggle_done(task):
    task["done"] = not task["done"]


def delete_task(task):
    state.tasks.remove(task)
    state.trash.append(task)


def toggle_menu():
    state.menu_open = not state.menu_open


def ask_empty(value):
    state.confirm_empty = value


def empty_trash():
    state.trash.clear()
    state.confirm_empty = False


def restore_task(task):
    if task in state.trash:
        state.trash.remove(task)
        state.tasks.append(task)


def clear_dialog():
    st.write(t["clear_msg"])
    yes, no = st.columns(2)
    if yes.button(t["yes"], key="clear_yes", type="primary", width="stretch"):
        state.trash.extend(state.tasks)
        state.tasks.clear()
        st.rerun()
    if no.button(t["no"], key="clear_no", width="stretch"):
        st.rerun()


def trash_dialog():
    if not state.trash:
        st.write(t["trash_empty"])
    elif state.confirm_empty:
        st.write(t["empty_msg"])
        yes, no = st.columns(2)
        yes.button(t["yes"], key="empty_yes", type="primary", on_click=empty_trash, width="stretch")
        no.button(t["no"], key="empty_no", on_click=ask_empty, args=(False,), width="stretch")
    else:
        for task in state.trash:
            label, action = st.columns([3, 2], vertical_alignment="center")
            label.text(task["text"])
            action.button(t["restore"], key=f"restore_{task['id']}", on_click=restore_task,
                          args=(task,), width="stretch")
        st.button(t["empty_btn"], key="empty_ask", type="primary", on_click=ask_empty, args=(True,))


def about_dialog():
    st.write(t["about_msg"])
    if GITHUB_URL:
        st.link_button("GitHub", GITHUB_URL)


dim = "fr" if state.lang == "en" else "en"
st.html(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap');
.stApp {{ background:#839788; }}
.stApp, .stApp p, .stApp button, .stApp input, .stApp h2,
[role="dialog"] p, [role="dialog"] button {{ font-family:'Lato',sans-serif !important; }}
header[data-testid="stHeader"] {{ display:none; }}
.block-container {{ padding:.75rem 1.25rem 3rem; }}

.st-key-lang {{ width:120px; gap:0; }}
.st-key-lang button {{ background:transparent; border:0; color:#000; min-height:0; padding:2px 8px; }}
.st-key-lang button p {{ font-size:1.25rem; }}
.st-key-lang_{state.lang} button p {{ font-weight:900; }}
.st-key-lang_{dim} button {{ opacity:.5; }}

.logo {{ display:block; width:min(460px,90%); margin:-2rem auto .5rem; }}

.st-key-entry {{ background:#000; border:8px solid #5A00EF; border-radius:12px;
  padding:8px; }}
.st-key-entry [data-baseweb="input"], .st-key-entry [data-baseweb="base-input"],
.st-key-entry input {{ background:#000 !important; border-color:#000; color:#fff;
  -webkit-text-fill-color:#fff; caret-color:#fff; font-size:1.15rem; }}
.st-key-entry [data-baseweb="input"]:focus-within {{ border-color:#fff; }}
.st-key-entry input::placeholder {{ color:#fff; -webkit-text-fill-color:#bbb; }}
[data-testid="InputInstructions"] {{ display:none; }}

.st-key-list {{ background:#000; border:8px solid #5A00EF; border-radius:12px;
  padding:20px; min-height:460px; gap:10px; }}
[class*="st-key-row_"] {{ background:#888; border-radius:8px; padding:12px 14px; }}
[class*="st-key-done_"] button, [class*="st-key-del_"] button {{ width:40px; height:40px;
  min-height:40px; padding:0; border-radius:6px; background:#000; border:2px solid #000; }}
[class*="st-key-done_"] button {{ color:#00EE5B; }}
[class*="st-key-del_"] button {{ color:#f00; margin-left:auto; display:flex; }}
[class*="st-key-done_"] button p, [class*="st-key-del_"] button p {{ font-size:1.4rem;
  font-weight:900; line-height:1; }}
.task {{ color:#000; font-size:1.15rem; overflow-wrap:anywhere; }}
.task.done {{ text-decoration:line-through; opacity:.6; }}

.st-key-menu {{ max-width:160px; gap:0; }}
.st-key-menu_toggle button {{ background:#7F4F69; color:#000; border:0;
  border-radius:10px 10px 0 0; }}
.st-key-menu_items {{ background:#000; padding:10px; gap:10px; border-radius:0 0 10px 10px; }}
.st-key-menu_items button {{ background:#00EE5B; color:#000; border:0; border-radius:6px;
  min-height:48px; }}
.st-key-menu button p {{ font-size:1.1rem; font-weight:700; }}
.stApp button:hover {{ filter:brightness(1.12); }}
.stApp button:focus-visible {{ outline:3px solid #fff; }}
</style>
""")

with st.container(key="lang"):
    for code, name in (("en", "English"), ("fr", "Français")):
        st.button(name, key=f"lang_{code}", on_click=set_language, args=(code,), width="stretch")

logo = base64.b64encode(LOGO.read_bytes()).decode()
st.html(f'<img class="logo" src="data:image/png;base64,{logo}" alt="Clearness">')

_, center, side = st.columns([1, 2.4, 1])

with center:
    with st.container(key="entry"):
        st.text_input("Task", key="new_task", placeholder=t["placeholder"],
                      on_change=add_task, label_visibility="collapsed")

_, center, side = st.columns([1, 2.4, 1])

with center, st.container(key="list"):
    for task in state.tasks:
        with st.container(key=f"row_{task['id']}"):
            circle, label, cross = st.columns([1, 9, 1], vertical_alignment="center")
            circle.button("✓" if task["done"] else " ", key=f"done_{task['id']}",
                          on_click=toggle_done, args=(task,))
            css = "task done" if task["done"] else "task"
            label.html(f'<div class="{css}">{html.escape(task["text"])}</div>')
            cross.button("✕", key=f"del_{task['id']}", on_click=delete_task, args=(task,))

with side, st.container(key="menu"):
    st.button("MENU", key="menu_toggle", on_click=toggle_menu, width="stretch")
    if state.menu_open:
        with st.container(key="menu_items"):
            if st.button(t["clear"], key="m_clear", width="stretch"):
                st.dialog(t["clear"])(clear_dialog)()
            if st.button(t["trash"], key="m_trash", width="stretch"):
                state.confirm_empty = False
                state.show_trash = True
            else:
                state.show_trash = False
            export = "\n".join(
                f"[{'x' if task['done'] else ' '}] {task['text']}" for task in state.tasks
            )
            st.download_button(t["export"], export, file_name=t["file"], mime="text/plain",
                               key="m_export", on_click="ignore", width="stretch")
            if st.button(t["about"], key="m_about", width="stretch"):
                st.dialog(t["about"])(about_dialog)()
            if state.show_trash:
                st.dialog(t["trash"], on_dismiss="rerun")(trash_dialog)()
