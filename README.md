# NeuroMystery

**Integrating LLMs with Symbolic Reasoning for Consistent Interactive Mystery Generation** 

https://github.com/nityakollu/NeuroMystery 

**Sree Nitya Kollu, Scott Dunphy, Bryan Fittro**  
University of Maryland, Baltimore County

skollu1@umbc.edu, sdunphy1@umbc.edu, bfittro1@umbc.edu

## How to Run the Demo

You need Python 3.12 or newer. An OpenAI API key is optional: without one, the game uses its built-in keyword parser.

1. Clone the repository and open the project folder.

   ```
   git clone https://github.com/nityakollu/NeuroMystery.git
   cd NeuroMystery
   ```

2. Install the dependencies. Best to use python environment (venv)

   ```
   python -m pip install -r requirements.txt
   
   ```

3. (Optional) Turn on the LLM. Copy the example settings file:

   ```
   cp .env.example .env
   ```

   On Windows Command Prompt, use `copy .env.example .env` instead. Open `.env` and paste your OpenAI API key after `OPENAI_API_KEY=`. To use a different model than the default in `llm/client.py`, uncomment the `OPENAI_MODEL=` line and add the model name. `.env` is listed in `.gitignore`, so your key is never committed.

4. Start the game.

   ```
   streamlit run app.py
   ```

   Streamlit opens the game in your browser, usually at http://localhost:8501. The line under the title says **LLM: on** or **LLM: off**, so you can tell which parser is active. If the LLM call fails (no network, bad key, unknown model), the game logs a warning in the terminal and falls back to the keyword parser.

5. Run the tests (optional).

   ```
   python -m pytest -q
   python tools/check_mystery.py
   ```

   The test suite uses a fake LLM, so it needs no API key. `check_mystery.py` plays every path through the mystery and confirms every room and clue can be reached and the case can be solved.

## How to Play

You start in the Entrance Hall of Blackwood Manor. Your goal is to work out what happened to Arthur Blackwood and prove it with evidence.

| Action | Example command | What it does |
| --- | --- | --- |
| Move | `go to the library` | Walk to a connected room. The Secret Passage starts locked. |
| Look | `look around` | Describe the room and who is in it. |
| Search | `search the room` | Find any clues in the current room. |
| Ask | `ask eleanor about the library` | Hear what a ghost says about a topic. Some topics only open up later. |
| Confront | `confront eleanor about the torn glove` | Challenge a ghost with a clue you found that contradicts something they told you. |
| Solve | `solve: Arthur wasn't murdered, he escaped through the passage` | State your theory. It has to be right and backed by reliable evidence. |

With the LLM on, you can also type naturally, for example "Eleanor, were you in here the night Arthur disappeared?" With it off, stick to the command forms above.

The sidebar keeps track of your case:

- **Evidence**: clues you have found. A clue shown to be misleading is marked "(misleading)".
- **Contradictions**: conflicts between a ghost's statement and your evidence. Confronting the ghost reveals whether it was a lie, a mistaken memory, or misleading evidence.
- **Statements**: everything the ghosts have told you, including revised stories.
- **Locations**: rooms you can reach. Locked rooms show as "Unknown Location".

The ghosts stay in their rooms: Eleanor in the Library, Thomas in Arthur's Study, and Clara in the Drawing Room. Click **Restart Investigation** to start over.

## 1. Project Description

NeuroMystery is an interactive haunted-mansion mystery game which is both natural language and symbolic reasoning based. The player is an investigator who is tasked to investigate Blackwood Manor, which was the home of the previous owner, Arthur Blackwood, who mysteriously vanished. There are three ghosts in the mansion that are still related to that night. Player roams around different rooms, finds physical clues, asks members of the ghost set and combines their answers to try and piece together what could have happened to Arthur.

One of the main points of the game is that the characters aren’t always reliable sources of information. A ghost could knowingly ignore something, have limited knowledge, remember something incorrectly or simply believe something that is not true. For this, the system distinguishes between the character knowledge and beliefs, character claims, and player knowledge, in addition to the world truth. The language part is used for natural interaction, the symbolic part keeps these states and dictates the course of the investigation. This helps to avoid an answer that merely restates the facts of the mystery.

Eleanor Blackwood might say “I never went inside the library that night.” At this point, this is just what the player has heard. Later, the player finds Eleanor’s torn glove in the library and notes this evidence in his or her knowledge, but Eleanor’s claim is in conflict. The player can then confront Eleanor using the glove. The same contradiction may not be used by the player until the claim has been presented and the evidence found. This makes the evidence and the dialogue real and meaningful to the investigation.

In the current mystery, there are 3 ghosts, around 5 locations and a number of evidence related to Arthur’s disappearance. The player may traverse the mansion, look for clues and ask questions of people about various things and then challenge them when the clues contradict what they say. Some apparent contradictions could be due to incomplete information or to wrong beliefs, and the player must determine the cause through reasoning, considering both physical evidence and character testimony.

NeuroMystery draws on the concepts of previous research in interactive narrative and structured reasoning. The work of Façade showed how to use autonomous characters and computational drama management in an interactive story Mateas and Stern (2003)[^1] and the work of PAYADOR made an investigation of controllable neural story generation for interactive storytelling Góngora et al. (2024)[^2]. In Generative Agents, they showed that language-model-based agents can leverage past experiences and memories to reason about realistically acting characters  Park et al. (2023)[^3]. This work is also connected to our work which uses explicit reasoning and language models together. Language models are combined with symbolic solvers for logical reasoning in Logic-LMan et al. (2023)[^4] and symbolic representations of character beliefs are used in SymbolicToM for theory-of-mind reasoning Sclar et al. (2023)[^5]. NeuroMystery uses similar concepts in an interactive mystery where discrepancies between the truth of the world, the beliefs of its characters, and what the player knows directly impact gameplay.

## 2. Frontend

The current prototype of the NeuroMystery is based on a web interface implemented in Text, using Streamlit. Players interact with the game via their own prompts rather than using predefined inputs. The interface displays the player’s current room and location, the descriptions of the rooms, the characters that are in the rooms, the history of the investigation, the evidence found, the contradictions detected, and the accessible rooms.

The user may type in a command line like ‘Go to the library’, ‘Search the room’, ‘Ask Eleanor about the library’, or ‘Confront Eleanor about the torn glove’. Depending on the state of the game, the information shown by the interface can vary according to each of the actions. If you find in the library for instance that Eleanor’s glove is torn, or that her grandfather clock is broken, you can then add it to the Evidence panel. If the player has previously heard Eleanor say that she didn’t go in to the library then the player finding the glove also makes the contradiction show up in the Contradictions panel.

The interface then shows the player what he knows, not all information about the mystery. Hides undiscovered evidence, shows locations which are not unlocked as unknown. This will enable the investigation to be developed over a period of time as the player explores the mansion, asks the characters questions and links their words with physical evidence.

## 3. Backend

NeuroMystery is a neuro-symbolic architecture, which decomposes symbolic game state from natural-language interaction. It is a natural language action parser, a symbolic game engine, a structured mystery knowledge base, and the Streamlit front-end are the current prototype. The symbolic layer deals with the facts of the mystery, and checks the validity of player actions.

The structured action is then handed over to the symbolic game engine. The engine compares the action to the world truth, the action against the action claims, player knowledge, the discovered evidence, and rules of the game. The language-processing part of it thus has no direct influence on the mystery state.

In other words, if the player has found the glove and has heard Eleanor say she never went into the library, then the confrontation is valid, but if he hasn’t heard her say she never went into the library, then the confrontation is invalid. If they are true, the contradiction is detected and the game state is changed. In conjunction with a lack of evidence or claim, the confrontation is not approved and does not alter the base state.

The new state is then used to create the response that is displayed to the player via the Streamlit interface. This separation makes sure that the information that is disclosed during the dialogue is in tune with the symbolic state of the mystery.

This pipeline is currently being achieved by a deterministic natural-language action parser and rule based responses. These language-processing elements will be replaced or augmented by an LLM in the next step of development to support more flexible interpretation of actions and character dialogue. The symbolic game engine will still keep track of the authoritative game state and validate actions to prevent direct manipulation of established facts by the generated language.

## 4. Backend Details

The current NeuroMystery back end is written in Python and features four major pieces - the knowledge base of the mystery, the player game state, the game engine, and the natural-language action parser. In the current prototype, there is no need to use an external dataset or have to train a model. Rather, the mystery and associated knowledge is manually encoded in a structured JSON file.

### 4.1. Mystery Knowledge Base

The mystery is located in a file named `mystery.json`. This file contains data needed to depict the Blackwood Manor mystery, such as the world truth, rooms, characters, clues, character knowledge and beliefs, character claims, and contradictions known.

The world truth are facts that are deemed to be authoritative by the game. For instance, in the current mystery, Eleanor went into the library, there is a secret passage, and Arthur used the secret passage. The player is not directly provided with these facts.

Each character is represented individually, with his or her own knowledge, beliefs and claims. This lets a character’s statement be different from what actually has happened in the world, but still be true. For instance, the world state documents that Eleanor went to the library, but Eleanor claims that she did not go into the library.

The location, description and content of the clues are also populated into the knowledge base. In the current prototype, clues can be found in Eleanor’s ripped up glove, a broken grandfather clock, a bloodied knife, Arthur’s unfinished letter, a family photo, and muddy footprints.

### 4.2. Player State

The component called `GameState` keeps state data which varies over the course of a single game session. This includes currently visited room, found hints, listened to character statements, detected contradictions, unlocked rooms etc.

Player knowledge is maintained separately from the complete mystery knowledge. Thus, it is not a fact that the player will know it just because a fact is in the knowledge base. Only when a player takes a certain action during the game, is information added to his/her state.

This is significant for contradiction detection. A contradiction is only made available when both the character claim and the evidence is heard.

### 4.3. Natural-Language Action Parser

The prototype is based on a deterministic natural-language action parser that transforms the players’ input into structured actions. It identifies common variations of commands, and maps character names, room names, clue names and investigation topics to their internal representation.

For example:

> “Confront Eleanor about the torn glove”

is converted into:

`CONFRONT(Eleanor, torn_glove)`

The parser also has some rooms that can be explored, including rooms for moving between different rooms, search for evidence, ask questions from characters, and confront characters. This gives some degree of natural language flexibility without sacrificing the structured actions for symbolic validation.

### 4.4. Game Engine and Symbolic Reasoning

The structured action is then passed to the `GameEngine` which decides how to impact the game. It verifies conditions to the requested action prior to changing the state. These checks are: if a room is accessible, if a character is present, if evidence has been found and if the player has heard the required claim of a character.

The engine also does contradiction detection. For instance, Eleanor’s contradiction in the library is a combination of her statement of not going into the library and her finding of her torn glove. If both are present in the player’s knowledge, it registers as a contradiction and can be presented in a confrontation.

The engine thus becomes the authoritative layer between the player language and the mystery state. Player actions do not alter world facts, nor produce evidence that has not been found.

### 4.5. Response Generation and LLM Integration

The implemented interactions are responded to through a rule-based approach in the current milestone. Character responses and the outcomes of confrontations are derived from existing information in the mystery knowledge base, and do not be created anew.

No training or fine-tuning of an LLM for the current prototype, and no external training set used. The existing natural language parser is also deterministic instead of LLM based.

For the next level of development, we intend to incorporate a prompted existing LLM to better flexibly interpret the input from the players and the dialogue of the character will be made more natural. The symbolic state will be given to the model and the game engine will still validate actions and changes to the game state. This maintains the language generation and symbolic reasoning, and avoids the generated dialogue changing the set mystery facts.


## 5. Team Members (Plan for Individual Contribution)

**Sree:** Primarily involved in the implementation and integration of the existing prototype. She has contributed to the development of the Streamlit interface, structuring the mystery knowledge base, implementation of the player state and game engine, development of the current natural-language action parsing, and connecting these to a playable investigation flow. She has also had projects on the overall neuro-symbolic architecture and the contradiction-detection logic. In the future, she will be working on LLM integration, linking generated dialogues to the symbolic game state and on system integration and testing.

**Scott:** Involved in the system planning and development of the symbolic reasoning design, as well as contributing to the project documentation. He has assisted with the organisation of the representation of the game state, the knowledge of players, character information and contradiction rules. In the future, he will be working on further refining and testing the symbolic reasoning elements, such as the rules of the game, the management of contradictions, and the validation of player moves.

**Bryan:** Participated in discussions about the mystery design, characters, locations, clues and the overall investigation. In the future, he will be working on making more mystery content, adding more interactions between the characters and clues, adding more progression of the mansion, and testing the full playable experience.

Everyone on the team will work together to implement missing parts, run the total mystery, address problems identified in play-testing and make up materials for the final demo and project.

## 6. LLM Use Statement

During this milestone, ChatGPT was utilized primarily for suggesting wording and structuring the documentation, front end headings, making occasional suggestions, and  troubleshooting. The team reviewed and finalized the project design, decisions and implementation, testing, and final content.

## References

[^1]: Michael Mateas and Andrew Stern. *Façade: An experiment in building a fully-realized interactive drama*. In Game Developers Conference, Game Design Track, 2003.

[^2]: Santiago Góngora, Luis Chiruzzo, Gonzalo Méndez, and Pablo Gervás. *PAYADOR: A minimalist approach to grounding language models on structured data for interactive storytelling and role-playing games*. In Proceedings of the 15th International Conference on Computational Creativity (ICCC), 2024.

[^3]: Joon Sung Park, Joseph C. O’Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, and Michael S. Bernstein. *Generative agents: Interactive simulacra of human behavior*. In Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST), 2023. doi: 10.1145/3586183.3606763.

[^4]: Liangming Pan, Alon Albalak, Xinyi Wang, and William Yang Wang. *Logic-LM: Empowering large language models with symbolic solvers for faithful logical reasoning*. In Findings of the Association for Computational Linguistics: EMNLP 2023, 2023.

[^5]: Melanie Sclar, Sachin Kumar, Peter West, Alane Suhr, Yejin Choi, and Yulia Tsvetkov. *Minding language models’ (lack of) theory of mind: A plug-and-play multi-character belief tracker*. In Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2023.
l Linguistics (Volume 1: Long Papers), 2023.
