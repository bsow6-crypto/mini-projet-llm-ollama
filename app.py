
import streamlit as st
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
# DESIGN CSS
# =====================================

st.markdown("""
<style>

/* Page générale */
#MainMenu, footer, header {
    visibility: hidden;
}

.stApp {
    background: #ffffff;
    color: #202123;
}

/* Barre latérale */
[data-testid="stSidebar"] {
    background: #f5f5f5;
    border-right: 1px solid #e5e5e5;
}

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
# INITIALISATION
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# =====================================
# FONCTION D'AFFICHAGE DES MESSAGES
# =====================================

def afficher_message(role, content):

    if role == "user":

        # Question utilisateur à droite
        espace, colonne = st.columns([1, 3])

        with colonne:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(
                    f'<div class="user-bubble">{content}</div>',
                    unsafe_allow_html=True
                )

    else:

        # Réponse d'Ada à gauche
        colonne, espace = st.columns([3, 1])

        with colonne:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(
                    f'<div class="assistant-bubble">{content}</div>',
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

    if st.button("＋ Nouveau chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown("### Historique")

    if not st.session_state.messages:

        st.caption("Aucune conversation pour le moment.")

    else:

        for message in st.session_state.messages:

            if message["role"] == "user":
                st.write("💬 " + message["content"][:35])

    st.divider()

    st.markdown("### ⚙️ Paramètres")

    models = get_available_models()

    if models:

        default_index = (
            models.index(DEFAULT_MODEL)
            if DEFAULT_MODEL in models
            else 0
        )

        selected_model = st.selectbox(
            "Choisir un modèle",
            models,
            index=default_index
        )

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

    # Afficher la question à droite
    afficher_message("user", prompt)

    # Générer la réponse d'Ada
    with st.spinner("Ada réfléchit..."):

        try:

            response = generate_response(
                prompt,
                history=st.session_state.messages[:-1],
                model=selected_model
            )

            # Enregistrer la réponse
            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            # Afficher la réponse à gauche
            afficher_message("assistant", response)

        except Exception as error:

            st.error(
                f"Une erreur est survenue : {error}"
            )
