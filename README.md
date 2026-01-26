# Local AI Dungeon Master - The One Ring 2e Edition

**Technical Documentation**

This project is a local, AI-powered Dungeon Master specifically designed for *The One Ring 2nd Edition* (El Anillo Único 2ª Edición). It leverages Google Gemini for narrative generation and a deterministic Python engine for rule enforcement.

## Architecture

The application follows a strict **3-Layer Architecture** to ensure separation of concerns between the AI's creativity and the game's rigid rules.

### 1. Layer A: The Engine (`src/engine/`)
**Responsibility**: Deterministic Rules, State Management, Math.
-   **`dice.py`**: Implements the Feat Die (d12) and Success Dice (d6) mechanics. Handles "Gandalf Rune", "Eye of Sauron", "Weary" state (canceling 1-3), and Favoured/Ill-favoured rolls.
-   **`character.py`**: Manages Character data (Attributes, Skills, Gear). Implements dynamic properties like `weary` (Endurance <= Load).
-   **`state.py`**: Tracks the global Game State (Phase, Journey Roles, Combat Stances).
-   **`combat.py`**: (Skeleton) Manages combat rounds and volleys.
-   **`journey.py`**: (Skeleton) Manages hex travel and hazards.

### 2. Layer B: Knowledge (`src/knowledge/`)
**Responsibility**: Static Data, PDF Ingestion, RAG.
-   **`loader.py`**: Uses `pypdf` to extract text from rulebooks.
-   **`library.py`**: Indexes the text for the AI context. currently loads `Caja de Inicio, Reglas.pdf` and character sheets.

### 3. Layer C: Interface (`src/ui/`, `src/ai/`)
**Responsibility**: User Interaction, AI Orchestration.
-   **`tui.py`**: A rich Terminal User Interface using the `rich` library. Displays panels for Party Status, Dice Results, and Streaming Text.
-   **`gemini.py`**: Wrapper for the Google Generative AI SDK. Maintains the "Persona" (Referee/Narrator/Secretary) and the Chat History.

## Installation & Setup

### Prerequisites
-   Python 3.10+
-   Google Gemini API Key

### Installation
1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Place your PDF rulebooks in the root directory:
    -   `Caja de Inicio, Reglas.pdf`
    -   `EAU_Hoja_de_personaje_y_compaa_Rellenable-SinComunidad.pdf`

### Configuration
Create a `.env` file:
```env
GOOGLE_API_KEY=your_api_key_here
```

## Usage
Run the main entry point:
```bash
python main.py
```

## Development
-   **Tests**: Run `python -m unittest discover tests` to verify dice logic.
-   **Extending**:
    -   To add new commands, modify `main.py` loop.
    -   To add new rules, implement them in `src/engine/` first, then expose via UI.

## License
MIT License.
