# Local AI Dungeon Master

A local, terminal-based Dungeon Master application powered by Google Gemini. Play tabletop RPGs with an AI that understands your specific rulebooks and settings.

![Icon](assets/icon.png)

## Features

-   **Local & Private**: Runs on your machine. No data is sent to third-party servers other than Google's Gemini API.
-   **PDF Context**: Upload your own rulebooks, setting guides, or character sheets (PDF). The AI reads them and uses them as the source of truth.
-   **Persistent Worlds**: Save and load your game sessions to pick up exactly where you left off.
-   **Rich Terminal UI**: A beautiful, immersive text interface.
-   **System Agnostic**: Works with D&D 5e, Pathfinder, OSR, or any custom system you have a PDF for.

## Installation

1.  **Clone or Download** this repository.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Get an API Key**:
    -   Get a free API key from [Google AI Studio](https://aistudio.google.com/).
    -   Set it as an environment variable: `export GOOGLE_API_KEY="your_key"` OR enter it when prompted by the app.

## Usage

### Running via Command Line
```bash
python main.py
```

### Running via Desktop Icon (Linux)
1.  Make the `.desktop` file executable (optional, depending on your DE).
2.  Move `LocalDM.desktop` to `~/.local/share/applications/` to see it in your app menu, or just double-click it on your desktop.

### How to Play
1.  **Start New Game**: Choose option 1.
2.  **Add Context**: Enter the paths to your PDF files. The AI will ingest them.
3.  **Adventure**: Type your actions. The DM will describe the results.
4.  **Commands**:
    -   `/save`: Save game.
    -   `/quit`: Quit.

## Credits
Powered by [Google Gemini](https://deepmind.google/technologies/gemini/) and [Rich](https://github.com/Textualize/rich).
# lotr-dm
