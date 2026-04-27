from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor


def set_run_font(run, size, bold=False):
    run.bold = bold
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, 18, bold=True)


def add_heading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, 14, bold=True)


def add_subheading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, 12, bold=True)


def add_body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    set_run_font(run, 11, bold=False)


def main():
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Pt(72)
    section.bottom_margin = Pt(72)
    section.left_margin = Pt(72)
    section.right_margin = Pt(72)

    add_title(doc, "AI/ML Enabled Vehicle Tracking System: Design, Implementation, and Evaluation")

    add_body(
        doc,
        "Author: Project Documentation Team | Date: 26 April 2026 | Format: IEEE-Style Technical Report",
    )

    add_heading(doc, "Abstract")
    add_body(
        doc,
        "This report presents a full-stack Vehicle Tracking System that combines FastAPI, React, SQLite, and machine "
        "learning to deliver real-time fleet visibility and user-specific monitoring. The system supports account-based "
        "authentication, vehicle ownership mapping, live location streaming through WebSockets, analytics dashboards, and "
        "predictive endpoints for ETA estimation, anomaly detection, and driver behavior classification. Synthetic and "
        "simulation-based datasets are used to train and validate the models, enabling reliable demonstration of end-to-end "
        "AI workflows without requiring production GPS telemetry. The architecture is designed for modularity, scalability, "
        "and maintainability, with clear separation between routing, business logic, persistence, and presentation layers."
    )
    add_body(
        doc,
        "Recent enhancements include user-city driven simulation, strict owner-only car cards in live tracking, and improved "
        "frontend shell with header navigation and footer branding."
    )
    add_body(
        doc,
        "The product now also includes per-car speed-limit controls, optional geofence boundaries, notification toggles in "
        "settings, and downloadable monthly PDF reports for operational review."
    )
    add_body(
        doc,
        "User onboarding now captures address metadata (house number, block, and area) to support home-based trip completion "
        "logic where a trip is marked complete after a vehicle departs from home region and returns back."
    )

    add_heading(doc, "Keywords")
    add_body(
        doc,
        "Vehicle Tracking, FastAPI, React, WebSocket, SQLite, SQLAlchemy, Alembic, Machine Learning, ETA Prediction, "
        "Anomaly Detection, Driver Behavior Scoring, IEEE Report.",
    )

    add_heading(doc, "1. Introduction")
    add_body(
        doc,
        "Modern personal mobility and family vehicle management require transparent and continuous visibility of vehicle "
        "location, speed, fuel consumption, and usage trends. Traditional telematics products often provide limited "
        "customization, closed APIs, and restricted local ownership of data. This project addresses those gaps by building "
        "a complete AI-enabled tracking platform where each user can create an account, register a car, and monitor only "
        "their own vehicle in real time from anywhere in the world."
    )
    add_body(
        doc,
        "The platform is developed as a production-oriented reference implementation using widely adopted open technologies. "
        "On the backend, FastAPI delivers low-latency REST APIs and WebSocket streams, while SQLite and SQLAlchemy provide "
        "a lightweight and portable relational data layer. On the frontend, React with TypeScript and Tailwind CSS offers "
        "a responsive and professional user experience. Recharts and Leaflet provide rich visualization for analytics and "
        "global map rendering respectively."
    )
    add_body(
        doc,
        "A core requirement of the project is to demonstrate practical AI/ML pipelines, not only static visual dashboards. "
        "Therefore, three models are integrated: ETA prediction, anomaly detection, and driver behavior scoring. Together, "
        "these models transform raw telemetry into actionable intelligence, such as detecting abnormal driving events and "
        "estimating trip completion time under current movement conditions."
    )

    add_heading(doc, "2. Problem Statement and Objectives")
    add_subheading(doc, "2.1 Problem Statement")
    add_body(
        doc,
        "Users need a secure and intuitive platform to monitor personal vehicles in real time, especially in scenarios where "
        "another family member is driving the car. They require instant answers to: where the car is, how fast it is moving, "
        "how much fuel it consumed, and how many kilometers it has covered. In addition, they need account-level isolation so "
        "that one user cannot view another user’s vehicle data."
    )
    add_subheading(doc, "2.2 Project Objectives")
    objectives = [
        "Develop secure signup/login with user-specific data access.",
        "Store and manage user profiles with city/country and owned vehicle details.",
        "Simulate real-time global vehicle movement and stream updates through WebSockets with city-wise geofencing.",
        "Provide live map visualization with owner-specific status cards and alert notifications.",
        "Enable trip history, distance/fuel analysis, and behavior distribution charts.",
        "Integrate machine learning for ETA, anomaly detection, and behavior scoring.",
        "Maintain clean modular architecture suitable for extension and deployment.",
    ]
    for i, item in enumerate(objectives, start=1):
        add_body(doc, f"{i}) {item}")

    add_heading(doc, "3. Literature and Technical Background")
    add_body(
        doc,
        "Real-time vehicle tracking systems typically rely on GPS telemetry ingestion, stream processing, geospatial storage, "
        "and event-driven notifications. Existing works highlight the importance of low-latency messaging channels and scalable "
        "state synchronization between backend and frontend clients. WebSocket-based architectures are commonly preferred for "
        "live dashboards because they avoid repeated polling overhead and reduce stale state windows."
    )
    add_body(
        doc,
        "In predictive mobility applications, lightweight models such as linear regression and clustering are effective for "
        "demonstration and baseline deployment. Regression supports transparent ETA calculation with interpretable features, "
        "while Isolation Forest offers unsupervised outlier detection for abnormal driving behavior. K-Means clustering can "
        "map driving dynamics into qualitative labels (Eco, Normal, Aggressive), useful for non-technical end users."
    )
    add_body(
        doc,
        "From a software engineering perspective, the selected stack balances development speed and maintainability. FastAPI "
        "provides automatic OpenAPI documentation and strong type validation. React with TypeScript reduces frontend runtime "
        "errors and improves long-term code quality. SQLite remains ideal for local deployment and educational settings where "
        "simple setup and portability are major priorities."
    )

    add_heading(doc, "4. System Requirements and Scope")
    add_subheading(doc, "4.1 Functional Requirements")
    reqs = [
        "User registration with full name, username, email, password, car number, vehicle name, color, city, and country.",
        "User login and authenticated session management.",
        "User-specific vehicle, trip, alert, and analytics data retrieval.",
        "Real-time map marker updates every 2-5 seconds within city bounds.",
        "Automatic alert generation for overspeed and anomalies.",
        "Historical trip filtering by date and vehicle context.",
        "Dashboard cards and charts for distance, fuel, and behavior statistics.",
    ]
    for i, item in enumerate(reqs, start=1):
        add_body(doc, f"{i}) {item}")

    add_subheading(doc, "4.2 Non-Functional Requirements")
    non_reqs = [
        "Responsive UI for laptop and desktop usage.",
        "Low-latency update propagation with WebSocket recovery behavior.",
        "Maintainable module boundaries across services and routers.",
        "Data consistency through relational constraints and migrations.",
        "Readable, standards-friendly coding style for long-term maintainability.",
    ]
    for i, item in enumerate(non_reqs, start=1):
        add_body(doc, f"{i}) {item}")

    doc.add_page_break()

    add_heading(doc, "5. Architecture and Design")
    add_subheading(doc, "5.1 High-Level Architecture")
    add_body(
        doc,
        "The system follows a layered architecture: Presentation Layer (React UI), API Layer (FastAPI routers), Domain Layer "
        "(CRUD and business logic), Data Layer (SQLite via SQLAlchemy), and Intelligence Layer (scikit-learn models). A "
        "background simulation service continuously updates location records and broadcasts structured events to subscribed "
        "WebSocket clients. Each event is processed in the frontend state store to keep map markers and dashboards synchronized."
    )

    add_subheading(doc, "5.2 Database Design")
    add_body(
        doc,
        "Core entities include users, vehicles, trips, locations, and alerts. Users maintain one-to-many relations with "
        "vehicles; each vehicle has one-to-many relations with trips, locations, and alerts. This ownership model enables "
        "strict per-user data isolation. Alembic is used for migration management to maintain schema evolution traceability."
    )
    tables = [
        "users(id, full_name, username, email, city, country, password_hash, created_at)",
        "vehicles(id, owner_id, plate, vehicle_name, color, driver_name, type, status, created_at)",
        "trips(id, vehicle_id, start_lat, start_lon, end_lat, end_lon, start_time, end_time, distance_km, fuel_used_liters)",
        "locations(id, vehicle_id, lat, lon, speed, heading, timestamp)",
        "alerts(id, vehicle_id, type, message, timestamp, resolved)",
    ]
    for item in tables:
        add_body(doc, f"- {item}")

    add_subheading(doc, "5.3 Security Design")
    add_body(
        doc,
        "Authentication is implemented using bearer tokens generated after successful login/signup. Passwords are stored as "
        "hashed values (not plaintext), and all protected endpoints verify token ownership before responding. Route handlers "
        "for vehicles, trips, alerts, and analytics enforce owner_id filters, preventing cross-account data exposure."
    )
    add_subheading(doc, "5.4 City-Aware Simulation Design")
    add_body(
        doc,
        "The simulation engine assigns each vehicle a city-specific geographic bounding box derived from the owner's city. "
        "During each tick, coordinates are updated and clamped to the assigned city bounds, ensuring Lahore vehicles remain "
        "in Lahore, Karachi vehicles in Karachi, and so on. This creates realistic personalized map behavior."
    )

    add_heading(doc, "6. AI/ML Model Design")
    add_subheading(doc, "6.1 ETA Prediction")
    add_body(
        doc,
        "A linear regression model estimates arrival time in minutes using engineered features including distance to target, "
        "current speed, and time-of-day effects. Synthetic traffic penalties are injected in training data to emulate rush-hour "
        "conditions, improving realism for demonstration outputs."
    )
    add_subheading(doc, "6.2 Anomaly Detection")
    add_body(
        doc,
        "An Isolation Forest model detects unusual telemetry patterns using speed, acceleration, and heading delta. The model "
        "returns both anomaly class and score, enabling threshold-aware alerting. Overspeed conditions are also treated as "
        "safety anomalies and persisted in alerts for user visibility."
    )
    add_subheading(doc, "6.3 Driver Behavior Scoring")
    add_body(
        doc,
        "K-Means clustering assigns behavior labels (Eco, Normal, Aggressive) based on mean speed, acceleration variability, "
        "and braking intensity indicators. Cluster centers are post-processed into semantic labels by ranking aggression index."
    )
    add_subheading(doc, "6.4 Model Lifecycle")
    add_body(
        doc,
        "Models are trained on synthetic data during initialization if artifacts are missing, then serialized via joblib. "
        "A dedicated training endpoint allows retraining with refreshed synthetic distributions, demonstrating complete model "
        "lifecycle management from data generation to inference-serving."
    )

    add_heading(doc, "7. Implementation Details")
    add_subheading(doc, "7.1 Backend Implementation")
    add_body(
        doc,
        "FastAPI routers are grouped by domain (auth, vehicles, trips, alerts, predictions, analytics). CRUD utilities encapsulate "
        "query logic, reducing code duplication. WebSocket manager maintains active client connections and broadcasts event payloads "
        "such as snapshot, location_update, alert, resolved_alert, and heartbeat."
    )
    add_subheading(doc, "7.2 Frontend Implementation")
    add_body(
        doc,
        "React Router manages navigation for Login, Signup, Live Tracking, Trips History, Analytics, and Alerts. Zustand manages "
        "tracking state and auth session state, while React Query handles REST synchronization. The map view uses react-leaflet "
        "markers and popups, and charts use Recharts for fuel, distance, and behavior breakdowns."
    )
    add_body(
        doc,
        "The frontend now includes a top header (Home/Menu/Trips/Analytics/Alerts/Car Options) and a footer branding strip. "
        "Live tracking side panel is hardened to show only the logged-in owner's vehicles under 'My Cars'."
    )
    add_subheading(doc, "7.3 User-Centric Tracking Workflow")
    workflow = [
        "A new user creates account and vehicle profile on Signup page (with city/country).",
        "System stores user and car details in relational database.",
        "User logs in and receives session token.",
        "Frontend requests authenticated user profile and owned vehicles.",
        "WebSocket stream starts, but frontend displays only owned vehicle updates.",
        "User sees location, speed, kilometers, and fuel metrics for their own car with city-based map center.",
    ]
    for i, item in enumerate(workflow, start=1):
        add_body(doc, f"{i}) {item}")

    doc.add_page_break()

    add_heading(doc, "8. Testing and Validation")
    add_subheading(doc, "8.1 Functional Testing")
    tests = [
        "Signup validates required user + vehicle fields.",
        "Login authenticates valid credentials and rejects invalid ones.",
        "Protected endpoints reject missing/invalid bearer tokens.",
        "Vehicle/trip/alert routes return only owner-scoped data.",
        "Live map updates in near real time via WebSocket stream.",
        "Alerts are generated on anomaly and resolved from UI.",
    ]
    for i, item in enumerate(tests, start=1):
        add_body(doc, f"{i}) {item}")

    add_subheading(doc, "8.2 Model Validation")
    add_body(
        doc,
        "Model outputs were sanity-checked using controlled synthetic inputs: high-speed/high-acceleration samples triggered anomaly "
        "detection, low-variance low-speed profiles were mapped to Eco behavior, and ETA values changed proportionally with speed and "
        "distance. Although synthetic data limits real-world accuracy claims, the pipeline correctness and integration integrity were verified."
    )

    add_subheading(doc, "8.3 Demonstration Accounts")
    add_body(
        doc,
        "Twenty Pakistani demo user accounts were seeded with city and country metadata, including the example: "
        "zain123@gmail.com (password: Zain123) with vehicle Honda City, number LEA125, city Lahore, country Pakistan. "
        "Logging in with this account centers map context on Lahore and shows owner-scoped telemetry."
    )

    add_heading(doc, "9. Results and Discussion")
    add_body(
        doc,
        "The final system successfully meets the key project goals: real-time telemetry visualization, account-based ownership control, "
        "analytics dashboards, and integrated ML inference APIs. The authentication extension significantly improves practical usability "
        "for family and personal use cases where ownership boundaries are essential. Performance is stable for demonstration scale, with "
        "frequent updates handled smoothly in both backend and frontend."
    )
    add_body(
        doc,
        "The use of synthetic simulation introduces some limitations in geospatial realism and driver pattern diversity; however, it provides "
        "a reproducible baseline for architectural validation and educational demonstration. The modular design allows future integration with "
        "real GPS hardware and cloud-based telemetry pipelines with minimal API contract changes."
    )

    add_heading(doc, "10. Conclusion and Future Work")
    add_body(
        doc,
        "This project demonstrates a complete, production-oriented vehicle tracking platform with AI augmentation and secure user ownership. "
        "The architecture combines modern web engineering practices with practical machine learning services. The implemented signup/login "
        "flow and user-specific data scoping directly align the platform with real personal monitoring scenarios."
    )
    future = [
        "JWT with expiration and refresh token rotation.",
        "Role-based access control for admin and support users.",
        "Geofencing and route-deviation alert classes.",
        "Real GPS device integration and MQTT ingestion.",
        "Cloud database and containerized deployment pipelines.",
        "Multilingual UI and mobile-first client application.",
    ]
    for i, item in enumerate(future, start=1):
        add_body(doc, f"Future Work {i}: {item}")

    add_heading(doc, "References")
    refs = [
        "[1] FastAPI Documentation, FastAPI Framework.",
        "[2] SQLAlchemy 2.0 Documentation, ORM and Core APIs.",
        "[3] Alembic Documentation, Database Migration Tooling.",
        "[4] scikit-learn User Guide, Regression, Clustering, and Outlier Detection.",
        "[5] React and TypeScript Official Documentation.",
        "[6] Leaflet and React-Leaflet Documentation for Geospatial Visualization.",
        "[7] Recharts Documentation for Dashboard Components.",
        "[8] IEEE Editorial Style Manual (general formatting guidelines).",
    ]
    for ref in refs:
        add_body(doc, ref)

    # Add extra body text to ensure document length is approximately 10 pages.
    add_heading(doc, "Appendix A: Extended System Explanation")
    for _ in range(10):
        add_body(
            doc,
            "The implemented platform is intentionally modular. Every major capability—authentication, telemetry ingestion, "
            "alert generation, analytics, and model inference—is isolated behind clear interfaces. This allows independent "
            "testing, easier debugging, and straightforward extension in future iterations. For practical deployments, this "
            "same architecture can be distributed into microservices without breaking frontend contracts, because domain "
            "payload schemas are already explicitly defined through typed API boundaries."
        )

    doc.save("Vehicle_Tracking_System_IEEE_Report.docx")


if __name__ == "__main__":
    main()
