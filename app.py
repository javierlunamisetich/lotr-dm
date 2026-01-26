import streamlit as st
import os
from dotenv import load_dotenv
from src.engine.core import engine
from src.engine.state import state

# Load Env
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

# Page Config
st.set_page_config(
    page_title="The One Ring AI DM",
    page_icon="assets/icon.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700&family=Lato:wght@400;700&display=swap');

    /* General Font Settings */
    html, body, [class*="css"] {
        font-family: 'Lato', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Cinzel', serif !important;
        color: #FFD700 !important;
        text-shadow: 2px 2px 4px #000000;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #1E1E1E;
        border-right: 1px solid #FFD700;
    }
    
    /* Chat Message Styling */
    .stChatMessage {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 215, 0, 0.2);
        border-radius: 10px;
        padding: 10px;
    }
    
    /* Button Styling */
    .stButton button {
        background-color: #2E2E2E;
        color: #FFD700;
        border: 1px solid #FFD700;
        font-family: 'Cinzel', serif;
        transition: all 0.3s ease;
    }
    .stButton button:hover {
        background-color: #FFD700;
        color: #000000;
        box-shadow: 0 0 10px #FFD700;
    }
    
    /* Input Field */
    .stTextInput input {
        background-color: #000000;
        color: #FFD700;
        border: 1px solid #555;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #FFD700 !important;
        font-family: 'Cinzel', serif;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Engine (but don't start game loop yet if not set up)
if "engine_initialized" not in st.session_state:
    if API_KEY:
        engine.initialize(API_KEY)
        st.session_state["engine_initialized"] = True
    else:
        st.error("Google API Key not found in .env")

# Session State for Setup
if "setup_complete" not in st.session_state:
    st.session_state["setup_complete"] = False
if "setup_step" not in st.session_state:
    st.session_state["setup_step"] = 1
if "temp_chars" not in st.session_state:
    st.session_state["temp_chars"] = []

# --- WIZARD FLOW ---
if not st.session_state["setup_complete"]:
    st.markdown("# 🕯️ Reunir la Compañía")
    
    # Step 1: Player Count
    if st.session_state["setup_step"] == 1:
        st.markdown("### Paso 1: ¿Cuántos héroes partirán a la aventura?")
        num_players = st.number_input("Número de jugadores", min_value=1, max_value=6, value=1)
        if st.button("Siguiente"):
            st.session_state["num_players"] = num_players
            st.session_state["setup_step"] = 2
            st.rerun()

    # Step 2: Character Creation
    elif st.session_state["setup_step"] == 2:
        st.markdown(f"### Paso 2: Crear Héroes ({len(st.session_state['temp_chars']) + 1}/{st.session_state['num_players']})")
        
        with st.form("char_form"):
            name = st.text_input("Nombre del Héroe")
            culture = st.selectbox("Cultura", ["Bardo", "Enano de Durin", "Elfo de Lindon", "Hobbit de la Comarca", "Hombre de Bree", "Montaraz del Norte"])
            calling = st.selectbox("Vocación", ["Capitán", "Campeón", "Mensajero", "Erudito", "Cazatesoros", "Guardián"])
            
            submitted = st.form_submit_button("Añadir Héroe")
            if submitted and name:
                from src.engine.character import Character
                new_char = Character(name, culture, calling)
                # Default stats based on calling (Simplified)
                if calling == "Campeón": new_char.strength = 5; new_char.heart = 4; new_char.wits = 3
                elif calling == "Cazatesoros": new_char.strength = 2; new_char.heart = 6; new_char.wits = 6
                elif calling == "Erudito": new_char.strength = 3; new_char.heart = 4; new_char.wits = 6
                else: new_char.strength = 4; new_char.heart = 4; new_char.wits = 4
                
                st.session_state["temp_chars"].append(new_char)
                
                if len(st.session_state["temp_chars"]) >= st.session_state["num_players"]:
                    st.session_state["setup_step"] = 3
                st.rerun()

    # Step 3: Adventure Selection
    elif st.session_state["setup_step"] == 3:
        st.markdown("### Paso 3: El Camino")
        adventure_type = st.radio("Elige tu aventura:", ["La Sombra del Pasado (Tutorial)", "Aventura Personalizada"])
        
        custom_context = ""
        if adventure_type == "Aventura Personalizada":
            custom_context = st.text_area("Describe el inicio de la aventura (Lugar, Objetivo, Atmósfera):")
        
        if st.button("¡Comenzar Aventura!"):
            # Finalize Setup
            for char in st.session_state["temp_chars"]:
                state.party.add_member(char)
            
            if adventure_type == "Aventura Personalizada" and custom_context:
                engine.current_scene.location = "Inicio Personalizado"
                engine.current_scene.goal = "Sobrevivir"
                # Inject context to DM
                engine.dm.load_context(custom_context)
                intro_prompt = f"Genera una introducción narrativa para esta aventura personalizada: {custom_context}. Describe el entorno y la situación inicial para los jugadores."
            else:
                # Default context
                engine.current_scene.location = "El Poney Pisador"
                engine.current_scene.goal = "Reunirse con Gandalf"
                intro_prompt = "Genera una introducción narrativa inmersiva para una partida de El Anillo Único. Los personajes están en la posada del Poney Pisador en Bree, esperando a Gandalf el Gris. Describe el ambiente, el humo de pipa, el ruido de la taberna y la lluvia afuera. Termina preguntando qué hacen."
            
            st.session_state["setup_complete"] = True
            
            # Generate Initial Narrative
            with st.spinner("El Maestro del Saber prepara la escena..."):
                response = engine.process_input(f"[SYSTEM: {intro_prompt}]")
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            st.rerun()

else:
    # --- MAIN GAME INTERFACE ---
    
    # Session State for Chat
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # --- SIDEBAR ---
    with st.sidebar:
        st.image("assets/icon.png", width=100)
        st.title("The One Ring")
        st.markdown("---")
        
        # Character Status
        st.subheader("Compañía")
        if state.party.members:
            # Character Selector if multiple
            char_names = [c.name for c in state.party.members]
            selected_char_name = st.selectbox("Héroe Activo", char_names)
            active_char = state.party.get_member(selected_char_name)
            
            if active_char:
                st.markdown(f"### **{active_char.name}**")
                st.caption(f"{active_char.culture} | {active_char.calling}")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Aguante", f"{active_char.endurance}/{active_char.max_endurance}")
                    st.metric("Esperanza", f"{active_char.hope}/{active_char.max_hope}")
                with col2:
                    st.metric("Sombra", active_char.shadow)
                    st.metric("Fatiga", active_char.fatigue)
                    
                # Conditions
                st.markdown("#### Estados")
                conditions = []
                if active_char.weary: conditions.append("Cansado")
                if active_char.wounded: conditions.append("Herido")
                if active_char.inspired: conditions.append("Inspirado")
                
                if conditions:
                    for cond in conditions:
                        st.warning(cond)
                else:
                    st.info("Sin estados negativos")
                
        else:
            st.error("Error: Sin personajes en la compañía.")

        # Scene Info
        st.markdown("---")
        if engine.current_scene:
            st.subheader("Escena Actual")
            st.markdown(f"**Lugar:** {engine.current_scene.location}")
            st.markdown(f"**Objetivo:** *{engine.current_scene.goal}*")
            st.markdown(f"**NPCs:** {', '.join(engine.current_scene.npcs)}")

        # Actions
        st.markdown("---")
        st.subheader("Acciones")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Tirar"):
                st.toast("Función de tirada manual pendiente")
        with col_b:
            if st.button("Descanso"):
                if state.party.members:
                    state.party.members[0].short_rest()
                    st.success("Descanso corto realizado.")
                    st.rerun()

    # --- MAIN CHAT ---
    st.markdown("# Diario de Aventura")

    # Display Chat History
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # User Input
    if prompt := st.chat_input("¿Qué haces ahora, aventurero?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("El Maestro del Saber consulta los pergaminos..."):
            response = engine.process_input(prompt)
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)

    # --- FOOTER ---
    with st.expander("Debug State"):
        st.json(state.to_dict())
