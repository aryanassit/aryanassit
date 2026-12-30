<div align="center">
  <img src="assets/profile-banner.svg" width="100%" alt="Aryan Sharma — Full-stack development and applied AI. Building the interface, connecting the API, integrating the model, and shipping the product.">
  <h1>Aryan Sharma</h1>
  <p><strong>Full-stack developer · Applied AI · B.Tech CSE</strong></p>
  <p>Gurugram, India · K.R. Mangalam University · Open to software engineering internships</p>
  <p>
    <a href="https://github.com/aryanassit/Portfolio"><strong>Portfolio</strong></a> &nbsp;·&nbsp;
    <a href="https://github.com/aryanassit/Portfolio/blob/main/assets/Aryan-Sharma-Resume.pdf"><strong>Résumé</strong></a> &nbsp;·&nbsp;
    <a href="https://www.linkedin.com/in/aryan-sharma-584a16378/">LinkedIn</a> &nbsp;·&nbsp;
    <a href="https://leetcode.com/u/aryannsharma01/">LeetCode</a> &nbsp;·&nbsp;
    <a href="mailto:aryanassit@gmail.com">Email</a>
  </p>
</div>

I build web applications that turn complex backend and AI workflows into usable interfaces. My project experience spans React and Next.js applications, Python REST APIs, browser media capture, and ML-powered dashboards. I'm currently strengthening algorithmic problem-solving in Java and studying system design.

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

## Technical toolkit

| Area | Technologies and demonstrated application |
| :--- | :--- |
| **Languages** | Java (DSA & OOP), Python (APIs & ML), JavaScript, TypeScript, SQL, C++ |
| **Frontend** | React, Next.js, HTML/CSS, Tailwind CSS, Recharts, Chart.js |
| **Backend** | FastAPI, Flask, REST APIs, authentication, async processing |
| **Applied AI** | Gemini API, RAG, TensorFlow/Keras, LSTM, FinBERT, OpenCV, MediaPipe |
| **Data** | Supabase/PostgreSQL, MongoDB, SQLite, SQLAlchemy |
| **Developer workflow** | Git/GitHub, GitHub Actions, Postman, Linux/WSL, Vercel, Render |
| **Computer science** | Data structures & algorithms, object-oriented programming, DBMS, operating systems; studying system design |

## Education & credentials

**B.Tech in Computer Science and Engineering** · K.R. Mangalam University · 2024–present  
CGPA: **8.76** (as listed in my portfolio)

- **Microsoft Certified: Azure Fundamentals (AZ-900)** · 2025
- **AWS Cloud Computing Fundamentals** · 2026
- **Goldman Sachs Controllers Job Simulation** · Forage, 2026 (virtual learning simulation)

## Engineering activity

<img src="assets/project-activity.svg" width="100%" alt="GitHub project activity snapshot showing the primary repository languages and latest repository push dates for four selected projects.">

The card uses public GitHub repository metadata, not estimated proficiency or personal commit counts. Repository pushes can include teammates and automation. [See my GitHub contribution history](https://github.com/aryanassit?tab=overview) · [How the card is generated](scripts/README.md).

## What I'm working toward

- Developing stronger Java DSA foundations through [LeetCode](https://leetcode.com/u/aryannsharma01/).
- Practising backend architecture, API design, testing, and secure deployment.
- Exploring AI-assisted applications that have clear data flows and measurable limitations.

**Let's connect.** I'm interested in software engineering internships, full-stack development and applied-AI opportunities. [LinkedIn](https://www.linkedin.com/in/aryan-sharma-584a16378/) · [Email](mailto:aryanassit@gmail.com)
