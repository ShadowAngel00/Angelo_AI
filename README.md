# Angelo AI Assistant

Un assistente AI flessibile e potente che può gestire qualsiasi tipo di richiesta, dalla creazione di siti web alle operazioni sui file, fino alle ricerche web in tempo reale.

## 🚀 Caratteristiche

- **Sistema AI Semplificato**: Interfaccia pulita con solo input utente e output AI
- **Multi-Provider**: Supporto per OpenAI, xAI Grok e OpenRouter AI
- **API Key Gratuita**: Supporto per chiavi API gratuite senza organizzazione
- **Tool Integrati**: Operazioni su file, comandi terminale, ricerca e modifica
- **Creazione Siti Web**: Generazione automatica di siti web per diversi tipi di business
- **Gestione Progetti**: Cartella dedicata con organizzazione automatica dei progetti
- **Indicatore di Caricamento**: Feedback visivo durante la generazione dei contenuti
- **Caricamenti Veloci**: Sistema ottimizzato per risposte rapide

## 📋 Prerequisiti

- Python 3.8 o superiore
- Chiave API OpenAI, xAI Grok o OpenRouter (opzionale, per funzionalità AI avanzate)

## 🛠️ Installazione

1. **Clona o scarica il progetto**
2. **Installa le dipendenze**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura la chiave API** (opzionale):
   
   **Provider Supportati:**
   - **OpenAI**: Chiavi che iniziano con `sk-`
   - **xAI Grok**: Chiavi che iniziano con `xai-`
   - **OpenRouter AI**: Chiavi OpenAI-compatibili con accesso a più modelli
   
   **Opzione 1 - File .env (raccomandato):**
   - Crea un file `.env` nella cartella del progetto
   - Aggiungi la tua chiave API:
     ```
     # Per OpenAI
     OPENAI_API_KEY=sk-your-openai-api-key-here
     
     # Per xAI Grok
     OPENAI_API_KEY=xai-your-grok-api-key-here
     
     # Per OpenRouter AI (con x-ai/grok-4-fast:free)
     OPENAI_API_KEY=sk-your-openrouter-key-here
     USE_OPENROUTER=true
     ```
   
   **Opzione 2 - Inserimento interattivo:**
   - Avvia il programma: `python Angelo_AI.py`
   - Quando richiesto, inserisci la tua chiave API
   - La chiave verrà salvata per la sessione corrente
   
   **Nota**: Entrambi i provider supportano chiavi API gratuite senza organizzazione

## 🎯 Utilizzo

### Avvio del Sistema
```bash
python Angelo_AI.py
```

### Esempi di Richieste

#### Creazione Siti Web
```
creami un sito per la mia palestra chiamata Fit Express
creami un sito per un ristorante italiano
creami un sito per un negozio di abbigliamento
```

#### Operazioni sui File
```
leggi il file config.txt
cerca la parola "function" nei file Python
elenca i file nella cartella corrente
```

#### Comandi Terminale
```
esegui il comando dir
avvia un server web
installa un pacchetto Python
```

#### Ricerche Web
```
cerca le ultime notizie su Python
trova informazioni aggiornate su AI
cerca tutorial per React
```

#### Gestione Progetti
```
crea un sito web per la mia palestra
crea un progetto Python per gestire inventario
mostra tutti i progetti creati
```

## 📁 Struttura del Progetto

```
Angelo_AI/
├── agents/                 # Moduli AI
│   ├── __init__.py
│   ├── agent.py           # Classe Agent
│   ├── function_tool.py   # Tool per funzioni
│   ├── runner.py          # Sistema di esecuzione
│   ├── ai_service.py      # Servizio AI e ricerca web
│   ├── loading_indicator.py # Indicatore di caricamento
│   └── project_manager.py # Gestione progetti
├── projects/              # Progetti generati (nuovo)
├── generated_content/     # Contenuti generati
├── Angelo_AI.py          # File principale
├── system_prompt.txt     # Prompt di sistema
├── requirements.txt      # Dipendenze
└── README.md            # Questo file
```

## 🔧 Funzionalità Disponibili

### Tool Integrati
- `read_file`: Legge file con supporto per sezioni specifiche
- `run_terminal_cmd`: Esegue comandi terminale
- `list_dir`: Elenca contenuti directory
- `grep_search`: Ricerca testuale nei file
- `edit_file`: Modifica file con sistema di patch
- `file_search`: Ricerca file per nome
- `delete_file`: Elimina file
- `create_project`: Crea una nuova cartella progetto
- `create_website_project`: Crea un progetto website completo
- `create_python_project`: Crea un progetto Python completo
- `list_projects`: Elenca tutti i progetti creati

### Sistema AI
- **Con OpenAI**: Risposte intelligenti e contestuali
- **Senza OpenAI**: Sistema di fallback funzionale
- **Ricerca Web**: Informazioni aggiornate da internet
- **Creazione Contenuti**: Siti web, documenti, script

## 🎨 Creazione Siti Web

Il sistema può creare automaticamente siti web per:
- Palestre e fitness
- Ristoranti
- Negozi di abbigliamento
- Servizi professionali
- E molto altro...

I siti includono:
- Design moderno e responsive
- Sezioni appropriate per il tipo di business
- Informazioni di contatto
- Styling CSS professionale

## 📁 Gestione Progetti

### Organizzazione Automatica
- Tutti i progetti vengono salvati nella cartella `projects/`
- Ogni progetto ha un nome univoco con timestamp
- Struttura organizzata per tipo di progetto

### Tipi di Progetto Supportati
- **Website Projects**: HTML, CSS, JS + README
- **Python Projects**: Python files + requirements.txt + README
- **General Projects**: Cartelle personalizzate

### Funzionalità
- Creazione automatica di cartelle progetto
- Generazione di README con istruzioni
- Organizzazione cronologica dei progetti
- Lista di tutti i progetti creati

## ⚡ Ottimizzazioni per Velocità

### Caricamenti AI Veloci
- **Temperatura ridotta** (0.3) per risposte più veloci e focalizzate
- **Token limitati** (1000) per generazione più rapida
- **Animazione veloce** (0.3s) per l'indicatore di caricamento
- **Nessun streaming** per completamento più veloce

### Esecuzione Tool Automatica
- **Tool calling automatico** - L'AI esegue automaticamente le funzioni
- **Creazione file immediata** - I file vengono creati durante la conversazione
- **Feedback istantaneo** - Conferma immediata della creazione
- **Decodifica HTML automatica** - Le entità HTML vengono convertite correttamente
- **Correzione entità HTML** - Risolto problema `&lt;`, `&gt;`, `&amp;` nei file generati

## 🔍 Ricerca Web

Il sistema può cercare informazioni aggiornate su:
- Notizie e eventi recenti
- Tecnologie e framework
- Tutorial e guide
- Qualsiasi argomento di interesse

## ⚙️ Configurazione Avanzata

### Variabili d'Ambiente
- `OPENAI_API_KEY`: Chiave API OpenAI per funzionalità AI avanzate

### Personalizzazione
- Modifica `system_prompt.txt` per personalizzare il comportamento dell'AI
- Aggiungi nuovi tool in `agents/function_tool.py`
- Estendi le funzionalità in `agents/ai_service.py`

## 🐛 Risoluzione Problemi

### Problema: "OpenAI API not available"
Se il sistema non riesce a connettersi all'API OpenAI:

1. **Verifica la chiave API:**
   - Controlla che la chiave API sia valida e attiva
   - Assicurati che inizi con `sk-`
   - Verifica che non ci siano spazi extra

2. **Configura la chiave API:**
   ```bash
   # Opzione 1: Crea file .env
   echo "OPENAI_API_KEY=sk-your-key-here" > .env
   
   # Opzione 2: Imposta variabile d'ambiente
   set OPENAI_API_KEY=sk-your-key-here
   ```

3. **Riavvia il sistema:**
   ```bash
   python Angelo_AI.py
   ```

### Problema: Chiave API richiede organizzazione
Se ricevi errori relativi all'organizzazione:
- Usa una chiave API personale gratuita
- Le chiavi gratuite non richiedono ID organizzazione
- xAI Grok non richiede mai un ID organizzazione

### Problema: File HTML con entità HTML (`&lt;`, `&gt;`, `&amp;`)
Se i file HTML generati contengono entità HTML:
- ✅ **RISOLTO**: Il sistema ora decodifica automaticamente le entità HTML
- I file HTML vengono generati con sintassi corretta
- Non è necessario correggere manualmente i file
- Il problema è stato risolto nelle funzioni `create_website_project()` e `create_python_project()`

### OpenAI non disponibile
Se vedi il messaggio "OpenAI not available":
1. Installa OpenAI: `pip install openai`
2. Aggiungi la chiave API nel file `.env`
3. Riavvia il sistema

### Dipendenze mancanti
Se ci sono errori di importazione:
```bash
pip install -r requirements.txt
```

### Ricerca Web non funziona
Per la ricerca web, installa BeautifulSoup4:
```bash
pip install beautifulsoup4
```

## 📝 Note

- Il sistema funziona anche senza OpenAI, usando un sistema di fallback
- Tutti i contenuti generati vengono salvati in `generated_content/`
- Il sistema supporta sia input in italiano che in inglese
- Le ricerche web sono limitate per rispettare i termini di servizio

## 🤝 Contributi

Sentiti libero di contribuire al progetto:
- Aggiungi nuovi tool
- Migliora il sistema di ricerca web
- Estendi le funzionalità di creazione contenuti
- Ottimizza le performance

## 📄 Licenza

Questo progetto è open source e disponibile sotto licenza MIT.
