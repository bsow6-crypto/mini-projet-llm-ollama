
import streamlit as st
import html

from llm import generate_response, get_available_models
from config import APP_TITLE, APP_DESCRIPTION, DEFAULT_MODEL


# =====================================
# CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Ada - Assistant intelligent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================
# INITIALISATION
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_model" not in st.session_state:
    st.session_state.selected_model = DEFAULT_MODEL


# =====================================
# DESIGN CSS
# =====================================

st.markdown("""
<style>

/* Page générale */
#MainMenu,
footer {
    visibility: hidden;
}

/* IMPORTANT : garder l'en-tête visible */
header {
    visibility: visible !important;
    display: block !important;
    background: transparent !important;
}

[data-testid="stHeader"] {
    visibility: visible !important;
    display: block !important;
    background: transparent !important;
}

/* Bouton d'ouverture de la barre latérale */
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
}

/* Application */
.stApp {
    background: #ffffff;
    color: #202123;
}

/* Barre latérale */
[data-testid="stSidebar"] {
    background-color: #f5f5f5 !important;
    border-right: 1px solid #e5e5e5;
    min-width: 260px;
}

[data-testid="stSidebar"] > div:first-child {
    background-color: #f5f5f5;
}

/* Titre Ada */
.sidebar-title {
    font-size: 27px;
    font-weight: 700;
    padding: 10px 0 20px 0;
    color: #202123;
}

/* Titre d'accueil */
.main-title {
    font-size: 36px;
    font-weight: 700;
    text-align: center;
    margin-top: 120px;
    color: #202123;
}

.subtitle {
    text-align: center;
    color: #777777;
    font-size: 17px;
    margin-bottom: 40px;
}

/* Bulles de discussion */
.user-bubble {
    background: #eeeeee;
    color: #202123;
    padding: 12px 18px;
    border-radius: 18px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.assistant-bubble {
    background: #f7f7f8;
    color: #202123;
    padding: 12px 18px;
    border-radius: 18px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

/* Zone de saisie */
[data-testid="stChatInput"] {
    border-radius: 22px;
    border: 1px solid #dddddd;
    background: white;
}

/* Boutons */
.stButton button {
    border-radius: 12px;
    border: none;
    background: #202123;
    color: white;
    padding: 10px 18px;
}

.stButton button:hover {
    background: #444654;
    color: white;
}

/* Sélecteur */
[data-testid="stSelectbox"] {
    border-radius: 10px;
}

/* Mobile */
@media (max-width: 768px) {
    .main-title {
        font-size: 27px;
        margin-top: 70px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# FONCTION D'AFFICHAGE DES MESSAGES
# =====================================

def afficher_message(role, content):

    safe_content = html.escape(str(content)).replace("\n", "<br>")

    if role == "user":

        espace, colonne = st.columns([1, 3])

        with colonne:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(
                    f'<div class="user-bubble">{safe_content}</div>',
                    unsafe_allow_html=True
                )

    else:

        colonne, espace = st.columns([3, 1])

        with colonne:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(
                    f'<div class="assistant-bubble">{safe_content}</div>',
                    unsafe_allow_html=True
                )


# =====================================
# BARRE LATÉRALE
# =====================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">🤖 Ada</div>',
        unsafe_allow_html=True
    )

    # Nouveau chat
    if st.button("＋ Nouveau", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    # Historique
    st.markdown("### Historique")

    if not st.session_state.messages:

        st.caption("Aucune conversation pour le moment.")

    else:

        for message in st.session_state.messages:

            if message["role"] == "user":

                titre = message["content"][:35]

                if len(message["content"]) > 35:
                    titre += "..."

                st.caption("💬 " + titre)

    st.divider()

    # Paramètres
    st.markdown("### ⚙️ Paramètres")

    models = get_available_models()

    if models:

        if st.session_state.selected_model not in models:
            st.session_state.selected_model = (
                DEFAULT_MODEL
                if DEFAULT_MODEL in models
                else models[0]
            )

        selected_model = st.selectbox(
            "Choisir un modèle",
            models,
            index=models.index(st.session_state.selected_model)
        )

        st.session_state.selected_model = selected_model

    else:

        st.error("Impossible de contacter Ollama.")
        st.stop()

    st.divider()

    st.caption("Propulsé par Ollama")
    st.caption("Assistant intelligent Ada")


# =====================================
# PAGE PRINCIPALE
# =====================================

if not st.session_state.messages:

    st.markdown(
        '<div class="main-title">Bonjour, je suis Ada 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Comment puis-je vous aider aujourd’hui ?'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================
# AFFICHAGE DE L'HISTORIQUE
# =====================================

for message in st.session_state.messages:

    afficher_message(
        message["role"],
        message["content"]
    )


# =====================================
# ZONE DE DISCUSSION
# =====================================

prompt = st.chat_input("Écrivez votre message à Ada...")


if prompt:

    # Enregistrer la question
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Générer la réponse
    with st.spinner("Ada réfléchit..."):

        try:

            response = generate_response(
                prompt,
                history=st.session_state.messages[:-1],
                model=st.session_state.selected_model
            )

            # Enregistrer la réponse
            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

        except Exception as error:

            st.error(
                f"Une erreur est survenue : {error}"
            )

    # Réafficher la conversation
    st.rerun()
