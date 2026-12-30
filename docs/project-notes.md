# Project architecture & contribution notes

## Selected engineering work

| Project | What it does and what I contributed |
| :--- | :--- |
| **[MockStar](https://github.com/aryanassit/MOCKSTAR)** · AI interview practice<br>Next.js · TypeScript · FastAPI · Supabase · Gemini | Résumé-grounded questions, recorded answers and a retrieval-based feedback coach. **My focus:** authentication, frontend UI, MediaRecorder and Web Audio voice-activity detection. I also contributed API and dashboard changes. [Live demo](https://mockstar-7414.vercel.app/) · [Interview implementation](https://github.com/aryanassit/MOCKSTAR/blob/main/ai-mock-interview/app/interview/page.tsx) |
| **[NeuroTrade AI](https://github.com/aryanassit/NeuroTrade_AI)** · Team ML research<br>React · FastAPI · LSTM · FinBERT · MongoDB | Combines historical price-trend estimation and headline sentiment in an interactive educational dashboard. **My focus:** React charting, tokenization and LSTM-related work. [Live demo](https://www.neurotradeai.tech/) · [API code](https://github.com/aryanassit/NeuroTrade_AI/blob/main/NueroTrade-AI-main/backend/main.py) · [Team source](https://github.com/LUcky220529/AI-Driven-Stock-Market-Sentiment-Prediction-System) |
| **[FinTrack](https://github.com/aryanassit/FINTRACK_PROJECT)** · Full-stack finance tracker<br>Flask · SQLAlchemy · SQLite · Chart.js | Transaction CRUD, category and monthly analytics, CSV/PDF exports. Modular routing and service-layer separation. [Transaction API](https://github.com/aryanassit/FINTRACK_PROJECT/blob/main/backend/routes/transactions.py) · [Export service](https://github.com/aryanassit/FINTRACK_PROJECT/blob/main/backend/services/export_service.py) |
| **[Developer Portfolio](https://github.com/aryanassit/Portfolio)** · Technical case studies<br>HTML · CSS · JavaScript · GitHub Actions | Documents architecture, individual vs. team contributions, trade-offs and project source links. Includes responsive design, accessibility features and automated static checks. [Project case studies](https://github.com/aryanassit/Portfolio/tree/main/projects) · [Quality checks](https://github.com/aryanassit/Portfolio/tree/main/scripts) |

<details>
<summary><strong>Deep dive: MockStar system design and engineering decisions</strong></summary>

The team separated the frontend interaction layer from FastAPI's post-recording processing pipeline. The browser records answers; the backend coordinates language-model analysis and video processing, and stored feedback is available to the retrieval-based coach.

```mermaid
flowchart LR
    A["Next.js / browser"] -->|"Auth & media"| S["Supabase"]
    A -->|"Request analysis"| B["FastAPI"]
    B -->|"Content feedback"| G["Gemini"]
    B -->|"Delivery estimates"| V["MediaPipe / OpenCV"]
    B -->|"Session context"| R["RAG coach"]
    R --> S
    B -->|"Results"| A
```

- **Concurrency:** independent language and vision analysis run together, rather than serially.
- **Resource constraints:** sampled frames and deferred analysis limit client and backend workload.
- **Resilience:** alternative model and vision-engine paths provide fallbacks.
- **Responsible use:** feedback is for practice; camera-derived signals are estimates, not hiring assessments.

[Vision service](https://github.com/aryanassit/MOCKSTAR/blob/main/ai-backend/services/vision_service.py) · [Retrieval service](https://github.com/aryanassit/MOCKSTAR/blob/main/ai-backend/services/rag_service.py) · [Full architecture](https://github.com/aryanassit/MOCKSTAR#-system-architecture)

</details>

<details>
<summary><strong>Deep dive: NeuroTrade AI data flow and limitations</strong></summary>

```mermaid
flowchart LR
    U["React dashboard"] --> F["FastAPI"]
    F --> P["Price history / LSTM"]
    F --> N["News / FinBERT"]
    P --> F
    N --> F
    F --> M["MongoDB cache"]
    F --> G["Gemini summary"]
    F --> U
```

The team used separate price and text pipelines, then combined results for frontend visualization. My work centered on the dashboard and model-related tasks. The output is an experimental research signal, not a validated trading strategy or financial advice.

[Training code](https://github.com/aryanassit/NeuroTrade_AI/blob/main/NueroTrade-AI-main/backend/train_lstm.py) · [Team documentation](https://github.com/LUcky220529/AI-Driven-Stock-Market-Sentiment-Prediction-System)

</details>

*MockStar and NeuroTrade are team projects. Live demos may require sign-in or depend on a running backend.*
