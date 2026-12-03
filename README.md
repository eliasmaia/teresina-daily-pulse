# Teresina Daily Pulse 📻🌵

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-AI-orange?style=flat&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![Groq](https://img.shields.io/badge/Groq-Llama%203.3-purple?style=flat&logo=groq&logoColor=white)](https://groq.com/)
[![Spotify Podcast](https://img.shields.io/badge/Spotify-Ouça%20no%20Spotify-1DB954?style=flat&logo=spotify&logoColor=white)](https://open.spotify.com/show/504MGJgBqPR2B2kNo1V8MG?si=59b19b93ce1b4867)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Teresina Daily Pulse** is an autonomous production engine that aggregates, deduplicates, summarizes, and converts local news from Teresina and Piauí (Brazil) into a ready-to-listen daily podcast episode with a valid RSS feed.

🎧 **Live Podcast:** Listen to published episodes directly on **[Spotify](https://open.spotify.com/show/504MGJgBqPR2B2kNo1V8MG?si=59b19b93ce1b4867)**!

---

* [English](#english)
* [Português](#portugues)

---

<a name="english"></a>
## 🇺🇸 English

### 🎯 Overview
Keeping up with local news across multiple portals can be fragmented and repetitive. **Teresina Daily Pulse** automates the entire editorial workflow:
1. **Scrapes** real-time news from major regional portals (Cidade Verde, G1 Piauí, and Portal Clube News).
2. **Deduplicates** overlapping stories using vector embeddings and cosine similarity.
3. **Structures & Summarizes** news into a cohesive radio broadcast script using LLMs with Pydantic schema validation.
4. **Synthesizes** human-like narration into an MP3 audio file using Edge-TTS.
5. **Publishes** episodes and updates a standard iTunes-compatible Podcast RSS feed (`public/feed.xml`), ready to be distributed on **Spotify**, Apple Podcasts, and other aggregators.

### 🧠 Core AI & Technical Architecture
Unlike basic scraper scripts, this project integrates production-grade AI techniques:

- **Semantic Deduplication (Embeddings):**
  Articles are converted into vector representations using Google's `gemini-embedding-001` model (with `text-embedding-004` fallback). By applying **Cosine Similarity** (threshold `0.82`), the engine clusters coverage of the same event across different outlets, combining them into rich multi-source summaries and eliminating duplicates.
- **Structured LLM Outputs & Fallbacks:**
  It leverages **Gemini** (`gemini-3.8-flash`, with fallback to `gemini-3.5-flash-lite`) and strict JSON schema enforcement via Pydantic (`DailyBulletin`). This ensures the output separates structured metadata (`category`, `location`, `headline`, `sources`) from the clean, markdown-free `audio_script`. If Gemini encounters rate limits or errors, it automatically falls back to **Groq** in JSON mode, selecting from a prioritized model list (`llama-3.3-70b-specdec`, `llama-3.1-8b-instant`, `qwen/qwen3-32b`, `openai/gpt-oss-120b`).
- **Asynchronous Web Scraping:** 
  Built with `curl_cffi` (impersonating real browser TLS fingerprints) and `BeautifulSoup4` inside a `ThreadPoolExecutor` to concurrently extract article bodies without getting blocked by anti-bot protections.
- **Text-to-Speech (TTS):** 
  Utilizes Microsoft's Edge-TTS (`pt-BR-AntonioNeural`) for natural prosody and news anchor delivery speed.

### ⚙️ Automation & Static Hosting (GitHub Actions + GitHub Pages)
The pipeline is designed to run on a schedule via **GitHub Actions** (and can also be executed directly via CLI or FastAPI):
1. **Scheduled Execution:** A GitHub Actions workflow runs the pipeline (`python main.py`), generating `public/episodes/teresina-daily-YYYY-MM-DD.mp3`, episode metadata `.json`, and updating `public/feed.xml`
2. **Repository & Pages Publication:** Generated static assets in `public/` are committed/published to the repository and served via **GitHub Pages**, providing public URLs for the RSS feed and audio episodes without requiring a persistent backend server

### 🎙 Podcast Distribution & RSS
The engine automatically generates metadata JSON files and compiles a standard `public/feed.xml` RSS file. You can submit this feed URL to **Spotify for Podcasters**, Apple Podcasts, or any podcast directory so listeners receive daily automated episodes without manual intervention.

### 🛠 Tech Stack
- **Backend & API:** Python 3.10+, FastAPI, Uvicorn.
- **AI & ML:** Google GenAI SDK (`google-genai`), Groq API, OpenAI SDK, Pydantic V2.
- **Web Scraping:** `curl_cffi`, BeautifulSoup4.
- **Audio, RSS & Automation:** `edge-tts`, Python standard `xml.etree.ElementTree`, GitHub Actions, GitHub Pages.

### 🚀 Quickstart
1. **Clone the repository:**
   ```bash
   git clone https://github.com/eliasmaia/teresina-daily-pulse.git
   cd teresina-daily-pulse
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure environment variables (`.env`):**
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   GROQ_API_KEY=your_groq_api_key (optional fallback)
   PODCAST_BASE_URL=https://your-domain.com/public
   ```
4. **Run the pipeline locally:**
   ```bash
   python main.py
   ```
   Or start the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

---

<a name="portugues"></a>
## 🇧🇷 Português

O **Teresina Daily Pulse** é uma engine automatizada de podcast diário que realiza scraping, deduplicação e sumarização de notícias de Teresina, Piauí, convertendo-as em um boletim de áudio profissional utilizando técnicas avançadas de IA.

🎧 **Ouça no Ar:** Confira os episódios já publicados no **[Spotify](https://open.spotify.com/show/504MGJgBqPR2B2kNo1V8MG?si=59b19b93ce1b4867)**!

### 🚀 Principais Funcionalidades

- **Scraping Automatizado:** Coleta inteligente de dados de múltiplos portais locais usando `curl_cffi` para garantir alta confiabilidade.
- **Deduplicação Semântica:** Agrupa notícias similares de portais diferentes para fornecer um feed limpo e sem repetições.
- **Roteiros Gerados por IA:** Roteiros em estilo de rádio profissional criados por LLMs de última geração.
- **TTS de Alta Qualidade:** Geração de voz natural via Edge-TTS (Microsoft).
- **Feed RSS de Podcast:** Atualiza automaticamente um feed RSS válido (`public/feed.xml`) para plataformas de podcast.

### 🤖 Implementação de IA (O "Cérebro")

Este projeto utiliza técnicas modernas de Inteligência Artificial para garantir qualidade e eficiência:

1. **Embeddings e Similaridade Semântica:**
   - Utiliza `gemini-embedding-001` (com fallback para `text-embedding-004`) para converter títulos e resumos em vetores de alta dimensão.
   - Implementa **Similaridade de Cosseno** (threshold `0.82`) para agrupar matérias relacionadas, garantindo que o mesmo fato não seja repetido.

2. **Structured LLM Outputs (Saídas Estruturadas):**
   - Utiliza **Gemini** (`gemini-3.8-flash`, com fallback para `gemini-3.5-flash-lite`) para gerar dados JSON estruturados via Pydantic.
   - Isso garante que a IA sempre siga um esquema editorial rígido (`DailyBulletin`), incluindo categorias, localizações exatas, manchetes, fontes e o roteiro de áudio (`audio_script`).

3. **Sistema de Fallback Inteligente:**
   - Uma arquitetura robusta multi-provedor que alterna automaticamente para o Groq em JSON mode caso o Gemini atinja limites ou falhe, selecionando a partir de uma lista priorizada de modelos (`llama-3.3-70b-specdec, llama-3.1-8b-instant, qwen/qwen3-32b, openai/gpt-oss-120b`).
4. **Síntese de Voz Neural (Text-to-Speech):**
   - Utiliza o **Edge-TTS** da Microsoft (`pt-BR-AntonioNeural`) para converter o roteiro final em áudio MP3 com prosódia natural e ritmo de locução jornalística.

### ⚙️ Automação com GitHub Actions e GitHub Pages

O fluxo de produção foi pensado para rodar de forma automatizada sem depender de um servidor web rodando o tempo todo:

- **GitHub Actions:** Executa o pipeline (`python main.py`) de forma agendada, gerando o `.mp3` e o `.json` do episódio em `public/episodes/` e atualizando `public/feed.xml`.
- **GitHub Pages:** Publica os arquivos estáticos da pasta `public/`, disponibilizando o feed RSS e os áudios na web para consumo no Spotify e em outros leitores de podcast.

### 🎙 Distribuição de Podcast e RSS

A engine salva os arquivos JSON de metadados de cada episódio e atualiza automaticamente o `public/feed.xml`. Uma vez publicado no GitHub Pages, basta cadastrar a URL do feed no **Spotify for Podcasters**, Apple Podcasts ou em qualquer agregador compatível com RSS para que novos episódios cheguem aos ouvintes sem intervenção manual.

### 🛠 Tecnologias Utilizadas

- **Backend:** Python 3.10+, FastAPI, Uvicorn.
- **IA / LLM:** Google GenAI (`google-genai`), Groq API, OpenAI SDK, Pydantic V2.
- **Scraping:** BeautifulSoup4 & `curl_cffi`.
- **Áudio, RSS & Automação:** `edge-tts`, `xml.etree.ElementTree`, GitHub Actions, GitHub Pages.

### 📦 Configuração e Execução

1. **Clonar e Instalar:**
   ```bash
   git clone https://github.com/eliasmaia/teresina-daily-pulse.git
   cd teresina-daily-pulse
   pip install -r requirements.txt
   ```
2. **Configurar Ambiente:** Crie um arquivo `.env` com:
   ```env
   GEMINI_API_KEY=sua_chave
   GROQ_API_KEY=sua_chave (fallback opcional)
   PODCAST_BASE_URL=https://seu-dominio.com/public
   ```
3. **Executar o Pipeline:**
   ```bash
   python main.py
   ```

---

*Developed with ❤️ for the Teresina community.*

