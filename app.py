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
    
    /* Background Image */
    .stApp {
        background-image: url("app/static/background.png"); /* Streamlit serves assets/ as static? No, need base64 or serving */
        /* Actually, simpler to just use color for now if serving is complex, but user asked for image. */
        /* Let's try standard file serving approach or base64. */
        /* For local file in assets/, we can use: */
        background-image: url("https://raw.githubusercontent.com/javierlunamisetich/lotr-dm/main/assets/background.png"); /* Fallback? No. */
        background-size: cover;
    }
</style>
""", unsafe_allow_html=True)

import base64
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

bg_img_path = "assets/background.png"
if os.path.exists(bg_img_path):
    bin_str = get_base64_of_bin_file(bg_img_path)
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{bin_str}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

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

# Session State for Chat (Always Initialize)
if "messages" not in st.session_state:
    st.session_state.messages = []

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
        
        from src.engine.character import Character, CULTURES
        
        with st.form("char_form"):
            name = st.text_input("Nombre del Héroe")
            
            culture_options = list(CULTURES.keys())
            culture = st.selectbox("Cultura Heroica", culture_options)
            
            # Get attribute sets for selected culture
            culture_data = CULTURES.get(culture, {})
            attr_sets = culture_data.get("attribute_sets", [])
            attr_labels = [s["label"] for s in attr_sets]
            
            selected_set_label = st.selectbox("Reparto de Atributos (Fuerza/Corazón/Mente)", attr_labels)
            
            calling = st.selectbox("Vocación", ["Capitán", "Campeón", "Mensajero", "Erudito", "Cazatesoros", "Guardián"])
            
            # Show derived stats preview
            selected_set = next((s for s in attr_sets if s["label"] == selected_set_label), None)
            if selected_set:
                st.caption(f"**Aguante:** {culture_data['base_endurance'] + selected_set['strength']} | **Esperanza:** {culture_data['base_hope'] + selected_set['heart']} | **Parada:** {selected_set['wits']}")
            
            submitted = st.form_submit_button("Añadir Héroe")
            if submitted and name:
                new_char = Character(name, culture, calling)
                
                # Apply selected attribute set
                if selected_set:
                    new_char.strength = selected_set["strength"]
                    new_char.heart = selected_set["heart"]
                    new_char.wits = selected_set["wits"]
                
                # Apply cultural skills
                cultural_skills = culture_data.get("skills", {})
                new_char.skills = cultural_skills.copy()
                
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

    # --- MAIN LAYOUT ---
col_chat, col_context = st.columns([2, 1])

with col_chat:
    st.markdown("# Diario de Aventura")
    
    # Chat History
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # PENDING ACTION CARD
    if engine.pending_action:
        with st.status("🎲 **Acción Propuesta**", expanded=True) as status:
            st.info(f"El Maestro del Saber propone: **{engine.pending_action.type}**")
            
            # Editable Fields
            if hasattr(engine.pending_action, 'skill'):
                new_skill = st.text_input("Habilidad", value=engine.pending_action.skill)
                engine.pending_action.skill = new_skill
            
            if hasattr(engine.pending_action, 'tn'):
                new_tn = st.number_input("Dificultad (TN)", value=engine.pending_action.tn)
                engine.pending_action.tn = new_tn
                
            # Modifiers
            col_mods = st.columns(3)
            is_weary = col_mods[0].checkbox("Cansado", value=False)
            is_favoured = col_mods[1].checkbox("Favorecida", value=False)
            is_inspired = col_mods[2].checkbox("Inspirado (Gastar Esperanza)", value=False)
            
            if is_weary: engine.pending_action.modifiers.append("weary")
            if is_favoured: engine.pending_action.modifiers.append("favoured")
            # Inspired logic would go here (update char hope)
            
            col_btn1, col_btn2 = st.columns(2)
            if col_btn1.button("🎲 TIRAR"):
                status.update(label="Resolviendo...", state="running")
                response = engine.resolve_pending_action(engine.pending_action)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
                
            if col_btn2.button("❌ Cancelar"):
                engine.pending_action = None
                st.rerun()

    # User Input (Disable if pending action?)
    if not engine.pending_action:
        if prompt := st.chat_input("¿Qué haces ahora, aventurero?"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.spinner("El Maestro del Saber consulta los pergaminos..."):
                response = engine.process_input(prompt)
                
                # If response is a prompt for action, it will be short.
                # If narrative, it will be long.
                # We append it either way, but if it's a pending action, the UI will update on rerun.
                if not engine.pending_action:
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    with st.chat_message("assistant"):
                        st.markdown(response)
                else:
                    st.rerun()

with col_context:
    st.markdown("### Contexto")
    tab1, tab2, tab3 = st.tabs(["📜 Hoja", "🌍 Mundo", "📖 Reglas"])
    
    with tab1:
        if state.party.members:
            c = state.party.members[0]
            st.json(c.to_dict()) # Placeholder for full sheet
            
    with tab2:
        st.markdown("#### Lugares Conocidos")
        st.json(state.world.locations)
        st.markdown("#### NPCs")
        st.json(state.world.npcs)
        
    with tab3:
        st.markdown("#### Consulta de Reglas")
        rule_query = st.text_input("Buscar regla...")
        if rule_query:
            st.info("Búsqueda RAG pendiente de implementación visual.")
