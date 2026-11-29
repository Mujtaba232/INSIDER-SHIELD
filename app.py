
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.pipeline import run_pipeline
from auth import authenticate, create_user, load_users







# ---------------- CUSTOM CSS STYLING ----------------

st.markdown("""
<style>

/* -------- APPLICATION BACKGROUND -------- */

.stApp {
    background-color: #F8FAFC !important;
    color: #172554 !important;
}

/* -------- INSIDERSHIELD LOGIN PAGE -------- */

.login-panel {
    background: linear-gradient(145deg, #0F172A, #172554, #1E40AF);
    padding: 55px 35px;
    border-radius: 18px;
    min-height: 480px;
    color: white;
}

.login-panel h1,
.login-panel h2,
.login-panel h3,
.login-panel p {
    color: white !important;
}

.login-panel p {
    line-height: 1.7;
}

.login-highlight {
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.15);
    padding: 13px;
    border-radius: 10px;
    margin-top: 14px;
}

.login-form-panel {
    background: #FFFFFF;
    padding: 35px 30px;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    min-height: 480px;
}

.login-form-panel h2,
.login-form-panel p {
    color: #172554 !important;
}

/* -------- DROPDOWNS -------- */

div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172554 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="select"] input {
    color: #172554 !important;
}

/* -------- METRIC CARDS -------- */

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #172554 !important;
}

/* -------- LOGIN BUTTON -------- */

div.stFormSubmitButton > button {
    background: #2563EB !important;
    color: white !important;
    border: none !important;
    border-radius: 9px !important;
    min-height: 45px;
    font-weight: 600;
}

div.stFormSubmitButton > button:hover {
    background: #1D4ED8 !important;
}

</style>
""", unsafe_allow_html=True)



# ---------------- AUTHENTICATION ----------------

if "authenticated_user" not in st.session_state:
    st.session_state.authenticated_user = None

if st.session_state.authenticated_user is None:

    st.markdown(
        "<h1 style='text-align:center;'>🛡️ InsiderShield</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Secure Access Portal | Insider Threat Monitoring"
        "</p>",
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 1.2, 1])

    with center:
        st.subheader("Welcome Back")
        st.caption("Sign in using your authorized account.")

        

        
        with st.form("login_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            show_password = st.checkbox("Show password")

            password = st.text_input(
                "Password",
                type="default" if show_password else "password",
                placeholder="Enter your password"
            )

            login_button = st.form_submit_button(
                "Sign In",
                use_container_width=True
            )

        if login_button:

            if not username.strip() or not password:
                st.warning("Please enter both username and password.")

            else:
                user = authenticate(username, password)

                if user:
                    st.session_state.authenticated_user = user
                    st.session_state.pipeline_results = None
                    st.rerun()

                else:
                    st.error("Invalid username or password.")

    st.stop()



# Current authenticated user
current_user = st.session_state.authenticated_user




# ---------------- CUSTOM STYLING ----------------

st.markdown("""

<style>
/* Main application background */
.stApp {
    background-color: #F8FAFC !important;
    color: #172554 !important;
}

/* Main content text */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp p,
.stApp label,
.stApp li,
.stApp [data-testid="stMarkdownContainer"] {
    color: #172554;
}

/* Sidebar background */
section[data-testid="stSidebar"] {
    background-color: #EAF2FF !important;
}

/* Sidebar text */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #172554 !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] button {
    background-color: #1D4ED8 !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
}

section[data-testid="stSidebar"] button p,
section[data-testid="stSidebar"] button span {
    color: #FFFFFF !important;
}

/* Radio navigation */
section[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #172554 !important;
}

/* Dashboard metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #172554 !important;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Input fields */
.stSelectbox label,
.stTextInput label {
    color: #172554 !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div {
    background-color: #FFFFFF !important;
    border-color: #CBD5E1 !important;
    color: #172554 !important;
}

div[data-baseweb="select"] input,
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea {
    color: #172554 !important;
}

/* Headings */
h1, h2, h3 {
    color: #172554 !important;
}

/* Captions */
.stCaption {
    color: #64748B !important;
}
</style>

""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("🛡️ InsiderShield")
st.sidebar.caption("INSIDER THREAT MONITORING SYSTEM")

st.sidebar.success(
    f"Logged in: {current_user['username']}"
)

st.sidebar.caption(
    f"Role: {current_user['role']}"
)

if st.sidebar.button("Logout", use_container_width=True):
    st.session_state.authenticated_user = None
    st.session_state.pipeline_results = None
    st.rerun()



# ---------------- ROLE-BASED NAVIGATION ----------------

pages = [
    "Dashboard",
    "Anomaly Detection",
    "Employee Risk Analysis",
    "Investigation Center",
    "Reports"
]

if current_user["role"] == "Admin":
    pages.append("User Management")

page = st.sidebar.radio(
    "NAVIGATION",
    pages
)


st.sidebar.divider()

st.sidebar.info(
    "Explainable Insider Threat Risk Scoring System"
)


# ---------------- PIPELINE EXECUTION ----------------

st.title("🛡️ InsiderShield")
st.caption("Employee Activity Monitoring & Insider Threat Risk Analysis")

if "pipeline_results" not in st.session_state:
    st.session_state.pipeline_results = None

if st.sidebar.button("▶ Run Security Analysis", use_container_width=True):

    try:
        with st.spinner("Analyzing employee activity logs..."):
            st.session_state.pipeline_results = run_pipeline()

        st.sidebar.success("Analysis completed successfully!")

    except Exception as error:
        st.error(f"Pipeline execution failed: {error}")


results = st.session_state.pipeline_results

if results is None:
    st.info(
        "Welcome to InsiderShield. Click 'Run Security Analysis' "
        "in the sidebar to process employee audit logs."
    )

    st.markdown("### System Features")

    col1, col2, col3 = st.columns(3)

    col1.info("**Anomaly Detection**\n\nIdentify unusual employee activity.")
    col2.info("**Risk Scoring**\n\nCalculate explainable employee risk scores.")
    col3.info("**Investigation**\n\nReview suspicious events and supporting evidence.")

    st.stop()


# ---------------- PREPARE DATA ----------------

anomalies_df = pd.DataFrame(results["anomalies"])
risk_df = pd.DataFrame(results["risk_results"])
explanations_df = pd.DataFrame(results["explanations"])
if not risk_df.empty and "risk_level" in risk_df.columns:
    risk_df["risk_level"] = (
        risk_df["risk_level"].astype(str).str.strip().str.lower()
        .replace({"moderate": "medium"})
    )

# Normalize once so charts, filters, and tables treat values such as
# "Medium" and "medium" as the same severity.
if not anomalies_df.empty and "severity" in anomalies_df.columns:
    anomalies_df["severity"] = (
        anomalies_df["severity"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

total_employees = len(results["baselines"])
total_anomalies = len(anomalies_df)

critical_count = (
    len(risk_df[risk_df["risk_level"].str.lower() == "critical"])
    if not risk_df.empty else 0
)

high_count = (
    len(risk_df[risk_df["risk_level"].str.lower() == "high"])
    if not risk_df.empty else 0
)

medium_risk_count = (
    len(risk_df[risk_df["risk_level"] == "medium"])
    if not risk_df.empty else 0
)

low_risk_count = (
    len(risk_df[risk_df["risk_level"] == "low"])
    if not risk_df.empty else 0
)

severity_employee_counts = {"low": 0, "medium": 0, "high": 0}
if not anomalies_df.empty and {"employee_id", "severity"}.issubset(anomalies_df.columns):
    severity_rank = {"low": 0, "medium": 1, "high": 2}
    highest_severity = (
        anomalies_df.assign(
            _severity_rank=anomalies_df["severity"].map(severity_rank).fillna(-1)
        )
        .groupby("employee_id")["_severity_rank"]
        .max()
        .map({rank: severity for severity, rank in severity_rank.items()})
    )
    severity_employee_counts.update(highest_severity.value_counts().to_dict())

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.header("Security Overview")

    st.caption("Summary of employee activity and detected risks.")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Employees Monitored", total_employees)
    col2.metric("Anomalies Detected", total_anomalies)
    col3.metric("Low Severity Employees", severity_employee_counts["low"])
    col4.metric("Medium Severity Employees", severity_employee_counts["medium"])
    col5.metric("High Severity Employees", severity_employee_counts["high"])

    risk_col1, risk_col2, risk_col3, risk_col4 = st.columns(4)
    risk_col1.metric("Low Risk", low_risk_count)
    risk_col2.metric("Medium Risk", medium_risk_count)
    risk_col3.metric("High Risk", high_count)
    risk_col4.metric("Critical Risk", critical_count)

    st.divider()

    
    left, right = st.columns(2)

    with left:
        st.subheader("Employee Risk Distribution")

        if not risk_df.empty:
            risk_df["risk_level"] = risk_df["risk_level"].astype(str).str.lower()
            risk_order = ["Low", "Medium", "High", "Critical"]
            risk_counts = (
                risk_df["risk_level"]
                .value_counts()
                .rename_axis("Risk Level")
                .reset_index(name="Employees")
            )
            risk_counts["Risk Level"] = risk_counts["Risk Level"].str.title()
            chart = px.pie(
                risk_counts,
                names="Risk Level",
                values="Employees",
                title="Employees by Risk Level",
                hole=0.45,
                color="Risk Level",
                template="plotly_white",
                category_orders={"Risk Level": risk_order},
                color_discrete_map={
                    "Critical": "#DC2626",
                    "High": "#7C3AED",
                    "Medium": "#2563EB",
                    "Low": "#16A34A"
                }
            )

            chart.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#172554")
            )
            chart.update_traces(textinfo="label+value+percent")

            st.plotly_chart(
                chart,
                use_container_width=True,
                theme=None
            )

    with right:
        st.subheader("Anomaly Severity")
        st.caption("The chart counts individual anomaly records; one employee may contribute several.")

        if not anomalies_df.empty:
            known_severities = ["low", "medium", "high"]
            severity_order = known_severities + sorted(
                set(anomalies_df["severity"].dropna().unique())
                - set(known_severities)
            )
            severity_counts = (
                anomalies_df["severity"]
                .value_counts()
                .rename_axis("Severity")
                .reset_index(name="Count")
            )

            chart = px.bar(
                severity_counts,
                x="Severity",
                y="Count",
                color="Severity",
                title="Detected Anomalies by Severity",
                template="plotly_white",
                category_orders={"Severity": severity_order},
                text="Count",
                color_discrete_map={
                    "low": "#16A34A",
                    "medium": "#2563EB",
                    "high": "#7C3AED"
                }
            )

            chart.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#172554"),
                title_font=dict(color="#172554"),
                xaxis=dict(title="Severity", tickfont=dict(color="#334155"), gridcolor="#E2E8F0"),
                yaxis=dict(title="Number of anomalies", tickfont=dict(color="#334155"), gridcolor="#E2E8F0"),
                showlegend=False
            )
            chart.update_traces(textposition="outside", cliponaxis=False)

            st.plotly_chart(
                chart,
                use_container_width=True,
                theme=None
            )

    st.subheader("Highest Risk Employees")

    if not risk_df.empty:
        st.dataframe(
            risk_df.sort_values("risk_score", ascending=False),
            use_container_width=True,
            hide_index=True
        )



# ---------------- ANOMALY DETECTION ----------------

elif page == "Anomaly Detection":

    st.header("Anomaly Detection")

    if anomalies_df.empty:
        st.success("No anomalies detected.")
    else:
        col1, col2 = st.columns(2)

        with col1:
            severity_options = ["All"] + sorted(
                anomalies_df["severity"].dropna().unique().tolist(),
                key=lambda severity: (
                    ["low", "medium", "high"].index(severity)
                    if severity in ["low", "medium", "high"] else 3,
                    severity
                )
            )

            selected_severity = st.selectbox(
                "Filter by severity",
                severity_options
            )

        with col2:
            employee_options = ["All"] + sorted(
                anomalies_df["employee_id"].dropna().unique().tolist()
            )

            selected_employee = st.selectbox(
                "Filter by employee",
                employee_options
            )

        filtered = anomalies_df.copy()

        if selected_severity != "All":
            filtered = filtered[
                filtered["severity"] == selected_severity
            ]

        if selected_employee != "All":
            filtered = filtered[
                filtered["employee_id"] == selected_employee
            ]

        st.write(f"Showing {len(filtered)} anomaly records.")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )


# ---------------- EMPLOYEE RISK ANALYSIS ----------------


elif page == "Employee Risk Analysis":

    st.header("Employee Risk Analysis")

    if risk_df.empty:
        st.info("No employee risk results available.")

    else:
        employee_ids = sorted(
            risk_df["employee_id"].unique().tolist()
        )

        selected_id = st.selectbox(
            "Select Employee",
            employee_ids
        )

        employee = risk_df[
            risk_df["employee_id"] == selected_id
        ].iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric("Employee ID", selected_id)
        col2.metric("Risk Score", f"{employee['risk_score']}/100")
        col3.metric("Risk Level", employee["risk_level"].upper())

        st.progress(
            min(max(float(employee["risk_score"]) / 100, 0.0), 1.0)
        )

        st.metric(
            "Total Anomalies",
            int(employee["total_anomalies"])
        )

        st.subheader("Contributing Signals")

        signals = employee["contributing_signals"]

        if isinstance(signals, str):
            signals = json.loads(signals)

        signals_df = pd.DataFrame(signals)

        st.dataframe(
    signals_df,
    use_container_width=True,
    hide_index=True,
    height=350,
    key="employee_signals"
)




# ---------------- INVESTIGATION CENTER ----------------

elif page == "Investigation Center":

    st.header("Investigation Center")
    st.caption("Review employee risk signals and supporting evidence.")

    if explanations_df.empty:
        st.info("No investigation records available.")

    else:
        employee_ids = sorted(
            explanations_df["employee_id"].dropna().unique().tolist()
        )

        selected_id = st.selectbox(
            "Choose employee for investigation",
            employee_ids
        )

        explanation = next(
            item for item in results["explanations"]
            if item["employee_id"] == selected_id
        )

        risk_score = float(explanation["risk_score"])
        risk_level = str(explanation["risk_level"]).strip().lower()
        risk_level = {"moderate": "medium"}.get(risk_level, risk_level).upper()
        signals = explanation.get("contributing_signals") or []

        evidence_count = sum(
            len(signal.get("events") or [])
            for signal in signals
        )

        st.subheader(f"Employee: {selected_id}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Risk Score", f"{risk_score:g}/100")
        col2.metric("Risk Level", risk_level)
        col3.metric("Evidence Records", evidence_count)

        st.progress(
            min(max(risk_score / 100, 0.0), 1.0)
        )

        st.info(explanation["risk_interpretation"])

        st.divider()
        st.subheader("Contributing Risk Signals")

        if not signals:
            st.success("No contributing risk signals found.")

        for signal in signals:

            title = signal.get("title", "Unknown Signal")
            points = signal.get("points", 0)
            occurrences = signal.get("occurrences", 0)

            with st.expander(
                f"{title}  |  {occurrences} occurrences",
                expanded=False
            ):

                st.write(signal.get("description", ""))

                metric1, metric2 = st.columns(2)

                metric1.metric("Risk Points", points)
                metric2.metric("Occurrences", occurrences)

                st.markdown("**Recommended Action**")
                st.info(
                    signal.get(
                        "recommendation",
                        "Review the associated activity."
                    )
                )

                events = signal.get("events") or []

                if events:
                    st.markdown("**Supporting Evidence**")

                    evidence_df = pd.DataFrame(events)

                    # Keep long JSON out of the main evidence table.
                    display_columns = [
                        col for col in [
                            "event_id",
                            "timestamp",
                            "severity",
                            "description"
                        ]
                        if col in evidence_df.columns
                    ]

                    if display_columns:
                        st.dataframe(
                            evidence_df[display_columns],
                            use_container_width=True,
                            hide_index=True
                        )
                    else:
                        st.dataframe(
                            evidence_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    # Show the complete original evidence separately.
                    for index, event in enumerate(events, start=1):
                        with st.expander(
                            f"View raw evidence #{index}"
                        ):
                            st.json(event)

                else:
                    st.caption(
                        "No supporting event records available."
                    )

        st.divider()
        st.warning(explanation["analyst_disclaimer"])



# ---------------- REPORTS ----------------

elif page == "Reports":

    st.header("Security Reports")

    output_paths = results["output_paths"]

    for report_name, report_path in output_paths.items():

        report_path = Path(report_path)

        st.subheader(report_name.replace("_", " ").title())

        if report_path.exists():

            st.success("Report generated successfully.")

            with open(report_path, "rb") as file:

                st.download_button(
                    label=f"Download {report_path.name}",
                    data=file.read(),
                    file_name=report_path.name,
                    key=report_name
                )

        else:
            st.error(f"Report not found: {report_path}")

    st.divider()

    st.caption(
        "InsiderShield risk scores identify unusual activity patterns. "
        "They do not establish malicious intent or prove misconduct."
    )
    
# ---------------- USER MANAGEMENT ----------------

elif page == "User Management":

    st.header("User Management")
    st.caption("Create additional authorized InsiderShield accounts.")

    if current_user["role"] != "Admin":
        st.error("Access denied.")
        st.stop()

    # Registered users
    st.subheader("Registered Users")

    users = load_users()

    if users:
        user_records = []

        for username, details in users.items():
            user_records.append({
                "Username": username,
                "Role": details.get("role", "Unknown"),
                "Status": "Active"
            })

        users_df = pd.DataFrame(user_records)

        col1, col2 = st.columns(2)

        col1.metric("Total Registered Users", len(users_df))

        col2.metric(
            "Administrators",
            len(users_df[users_df["Role"] == "Admin"])
        )

        st.dataframe(
            users_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No registered users found.")

    st.divider()

    # Create new user
    st.subheader("Create New User")

    with st.form("create_user_form"):

        new_username = st.text_input("New Username")

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        new_role = st.selectbox(
            "Assign Role",
            ["Admin", "Security Analyst"]
        )

        submit_user = st.form_submit_button(
            "Create User",
            use_container_width=True
        )

    if submit_user:
        if new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(new_username, new_password, new_role)
                st.success(f"Account '{new_username}' created successfully!")
            except ValueError as error:
                st.error(str(error))

